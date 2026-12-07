from __future__ import annotations
import argparse, csv, hashlib, json, os, platform, sys, time, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image

EXPECTED_CLASSES = [
    'dyed-lifted-polyps', 'dyed-resection-margins', 'esophagitis',
    'normal-cecum', 'normal-pylorus', 'normal-z-line', 'polyps',
    'ulcerative-colitis'
]
IMG_EXTS={'.jpg','.jpeg','.png','.bmp'}

def safe_extract(zip_path: Path, out: Path):
    out.mkdir(parents=True,exist_ok=True)
    root=out.resolve()
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            dest=(out/info.filename).resolve()
            if dest!=root and root not in dest.parents:
                raise ValueError(f'Unsafe archive path: {info.filename}')
        z.extractall(out)

def locate_dataset(root: Path):
    matches=[]
    for base,dirs,files in os.walk(root):
        names=set(dirs)
        if set(EXPECTED_CLASSES).issubset(names): matches.append(Path(base))
    if len(matches)!=1: raise RuntimeError(f'Expected one folder with 8 classes; found {matches}')
    return matches[0]

def read_index(folder: Path):
    records=[]
    for label in EXPECTED_CLASSES:
        files=sorted(p for p in (folder/label).rglob('*') if p.is_file() and p.suffix.lower() in IMG_EXTS)
        for p in files: records.append((p,label))
    counts=Counter(label for _,label in records)
    return records,counts

def build_split(records, hashes):
    rng=np.random.default_rng(42)
    query_ids=[]; gallery_ids=[]
    for label in EXPECTED_CLASSES:
        ids=[i for i,(_,y) in enumerate(records) if y==label]
        grouped={}
        for i in ids: grouped.setdefault(hashes[i],[]).append(i)
        groups=list(grouped.values()); rng.shuffle(groups)
        target=int(round(len(ids)*0.2))
        # Select whole byte-identical groups so exact copies never cross query/gallery.
        choices={0:[]}
        for group in groups:
            n=len(group)
            for total in sorted(list(choices.keys()),reverse=True):
                nxt=total+n
                if nxt<=target and nxt not in choices:
                    choices[nxt]=choices[total]+[group]
        if target not in choices:
            raise RuntimeError(f'Cannot form exact query count without splitting duplicates in {label}')
        selected={i for group in choices[target] for i in group}
        query_ids.extend(sorted(selected))
        gallery_ids.extend(i for i in ids if i not in selected)
    return np.array(query_ids),np.array(gallery_ids)

def pil_hsv_hist(image: Image.Image):
    arr=np.asarray(image.convert('HSV'),dtype=np.uint8)
    bins=[16,8,8]
    limits=[(0,256),(0,256),(0,256)]
    hist=np.histogramdd(arr.reshape(-1,3),bins=bins,range=limits)[0].astype(np.float32).reshape(-1)
    s=hist.sum()
    if s: hist/=s
    norm=np.linalg.norm(hist)
    if norm: hist/=norm
    return hist

def extract_embeddings(records, batch_size=32):
    import torch
    from torchvision.models import resnet50, ResNet50_Weights
    torch.set_num_threads(max(1,min(8,os.cpu_count() or 4)))
    device=torch.device('cpu')
    weights=ResNet50_Weights.DEFAULT
    model=resnet50(weights=weights)
    model.fc=torch.nn.Identity()
    model.eval().to(device)
    for p in model.parameters(): p.requires_grad_(False)
    mean=torch.tensor([0.485,0.456,0.406]).view(1,3,1,1)
    std=torch.tensor([0.229,0.224,0.225]).view(1,3,1,1)
    vectors=[]; histograms=[]; bad=[]
    started=time.time()
    for start in range(0,len(records),batch_size):
        batch=[]; valid=[]
        for i,(path,label) in enumerate(records[start:start+batch_size],start):
            try:
                with Image.open(path) as im:
                    im=im.convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
                    arr=np.asarray(im,dtype=np.float32)/255.0
                histograms.append(pil_hsv_hist(Image.fromarray((arr*255).astype(np.uint8))))
                batch.append(torch.from_numpy(arr).permute(2,0,1)); valid.append(i)
            except Exception as e:
                bad.append({'path':str(path),'error':repr(e)})
        if batch:
            x=torch.stack(batch).to(device)
            x=(x-mean)/std
            with torch.inference_mode(): z=model(x).cpu().numpy().astype(np.float32)
            z/=np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12)
            vectors.extend(z)
        done=min(start+batch_size,len(records))
        if done%256==0 or done==len(records):
            print(f'embedded {done}/{len(records)} in {time.time()-started:.1f}s',flush=True)
    if bad: raise RuntimeError(f'{len(bad)} images failed; see audit output')
    return np.stack(histograms),np.stack(vectors),weights.name

def metrics_for(similarities, q_labels, g_labels):
    ks=(5,10,20)
    out=[]
    ranks=np.argsort(-similarities,axis=1)
    for qi,order in enumerate(ranks):
        relevant=(g_labels[order]==q_labels[qi]).astype(np.int32)
        total=int(np.sum(g_labels==q_labels[qi]))
        row={'query':qi,'AP':0.0}
        hit_positions=np.flatnonzero(relevant)
        if len(hit_positions):
            precisions=np.cumsum(relevant)[hit_positions]/(hit_positions+1)
            row['AP']=float(precisions.sum()/total)
        for k in ks:
            hits=int(relevant[:k].sum())
            row[f'P@{k}']=hits/k
            row[f'R@{k}']=hits/total
        out.append(row)
    return out,ranks

def summarize(rows, labels):
    result={}
    for metric in ['P@5','P@10','P@20','R@5','R@10','R@20','AP']:
        result[metric]=float(np.mean([r[metric] if metric!='AP' else r['AP'] for r in rows]))
    result['mAP']=result.pop('AP')
    result['per_class']={}
    for label in EXPECTED_CLASSES:
        ids=[i for i,y in enumerate(labels) if y==label]
        result['per_class'][label]={}
        for metric in ['P@5','P@10','P@20','R@5','R@10','R@20','AP']:
            key='AP' if metric=='AP' else metric
            result['per_class'][label][metric]=float(np.mean([rows[i][key] for i in ids]))
        result['per_class'][label]['mAP']=result['per_class'][label].pop('AP')
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--zip',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--batch-size',type=int,default=32)
    args=ap.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    data_root=args.out/'data'
    if not any(data_root.iterdir()) if data_root.exists() else True:
        print('Extracting official archive...',flush=True); safe_extract(args.zip,data_root)
    folder=locate_dataset(data_root); records,counts=read_index(folder)
    with open(args.out/'dataset_audit.json','w',encoding='utf-8') as f:
        json.dump({'root':str(folder),'images':len(records),'class_counts':dict(counts)},f,indent=2)
    if len(records)!=4000 or any(counts[c]!=500 for c in EXPECTED_CLASSES):
        raise RuntimeError(f'Unexpected dataset size/class counts: {len(records)} {counts}')
    hashes=Counter(); hash_by_index=[]
    for path,label in records:
        h=hashlib.sha256()
        with open(path,'rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
        digest=h.hexdigest(); hashes[digest]+=1; hash_by_index.append(digest)
    dup_groups=sum(1 for n in hashes.values() if n>1)
    duplicate_items=sum(n for n in hashes.values() if n>1)
    q_ids,g_ids=build_split(records,hash_by_index)
    q_set=set(q_ids.tolist()); duplicate_crossings=0
    for digest,n in hashes.items():
        if n>1:
            sides={i in q_set for i,x in enumerate(hash_by_index) if x==digest}
            duplicate_crossings+=int(len(sides)>1)
    if duplicate_crossings: raise RuntimeError('Duplicate images cross query/gallery split')
    with open(args.out/'dataset_audit.json','w',encoding='utf-8') as f:
        json.dump({'root':str(folder),'images':len(records),'class_counts':dict(counts),
          'exact_duplicate_groups':dup_groups,'images_in_duplicate_groups':duplicate_items,
          'duplicate_groups_crossing_split':duplicate_crossings},f,indent=2)
    print(f'audit ok: {len(records)} images; {len(q_ids)} query, {len(g_ids)} gallery; duplicate groups={dup_groups}',flush=True)
    hists,cnn,weight_name=extract_embeddings(records,args.batch_size)
    import torch, torchvision
    labels=np.array([y for _,y in records],dtype=object)
    features={'S1':hists,'S2':cnn,'S3':np.concatenate([hists,cnn],axis=1)}
    # Both components are already independently L2-normalized; fused rows are normalized again.
    features['S3']/=np.maximum(np.linalg.norm(features['S3'],axis=1,keepdims=True),1e-12)
    all_results={}; examples=[]
    for scenario,featureset in features.items():
        q=featureset[q_ids]; g=featureset[g_ids]
        sims=q@g.T
        rows,ranks=metrics_for(sims,labels[q_ids],labels[g_ids])
        result=summarize(rows,labels[q_ids])
        all_results[scenario]=result
        for qi in range(min(24,len(q_ids))):
            qidx=q_ids[qi]
            for rankpos in ranks[qi,:5]:
                gidx=g_ids[rankpos]
                examples.append({'scenario':scenario,'query':str(records[qidx][0]),'query_label':records[qidx][1],
                    'retrieved':str(records[gidx][0]),'retrieved_label':records[gidx][1],
                    'cosine_similarity':float(sims[qi,rankpos])})
        print(scenario,{k:round(v,4) for k,v in result.items() if k!='per_class'},flush=True)
    with open(args.out/'retrieval_metrics.json','w',encoding='utf-8') as f:
        json.dump({'dataset':'Kvasir v1','seed':42,'query_count':len(q_ids),'gallery_count':len(g_ids),
          'query_gallery_split':'per class 20:80; no query included in gallery','classes':EXPECTED_CLASSES,
          'relevance':'same folder label','embedding_weights':weight_name,'device':'cpu',
          'runtime':{'python':sys.version.split()[0],'torch':torch.__version__,'torchvision':torchvision.__version__,
            'pillow':Image.__version__,'numpy':np.__version__,'os':platform.platform(),
            'cpu_threads':torch.get_num_threads(),'gpu_used':False,'batch_size':args.batch_size},
          'duplicate_hash_groups':dup_groups,'results':all_results},f,indent=2)
    with open(args.out/'retrieval_metrics.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['scenario','scope','class','P@5','P@10','P@20','R@5','R@10','R@20','mAP'])
        for scenario,res in all_results.items():
            def cells(obj): return [obj['P@5'],obj['P@10'],obj['P@20'],obj['R@5'],obj['R@10'],obj['R@20'],obj['mAP']]
            w.writerow([scenario,'overall','all',*cells(res)])
            for label,values in res['per_class'].items(): w.writerow([scenario,'class',label,*cells(values)])
    with open(args.out/'retrieval_examples.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=examples[0].keys());w.writeheader();w.writerows(examples)
    with open(args.out/'split_manifest.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['path','label','split'])
        qs=set(q_ids.tolist())
        for i,(path,label) in enumerate(records):w.writerow([path,label,'query' if i in qs else 'gallery'])
    print('COMPLETE',args.out.resolve(),flush=True)

if __name__=='__main__':main()
