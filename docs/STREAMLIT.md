# Educational Streamlit deployment

Open [Streamlit Community Cloud](https://share.streamlit.io/) with the account connected to the GitHub repository. Select **Create app**, choose the GitHub deployment option and supply the following settings.

| Setting | Value |
|---|---|
| Repository | kayeprojects/kvasir-medical-image-retrieval |
| Branch | main |
| Main file | app.py |
| Python under Advanced settings | 3.12 |
| Dependencies | requirements.txt at the repository root |
| Secrets | None |

[Streamlit deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy). The app reads precomputed nearest neighbours. The public deployment displays numerical results without any medical image files. To view images, select the extracted kvasir-dataset folder in the browser after choosing the query. The viewer matches local files by class and filename and creates temporary object URLs. No image upload is required. Directory selection requires a compatible browser. A local installation with the private contact sheets displays previews automatically.

After deployment, open the assigned URL in a signed-out window. Confirm a query displays ranked identifiers and scores. Change the class, scenario and cutoff. Test the optional local folder viewer. Compare original and reproduced metrics under Results and download a ranking CSV. Record the real URL only after these checks. A local address or a GitHub URL cannot verify a cloud deployment.

## Demonstration for a presentation

Select a query and keep its identifier fixed. Compare S3 with S4 and S5 at K = 10. Observe whether the labels of retrieved images change. Then switch to Results and compare aggregate P@10 and mAP. One example can illustrate the ranking mechanism but cannot establish the overall effect.

Only study images are offered as queries. No patient upload or diagnostic classification is available. Educational previews derive from K. Pogorelov et al., “KVASIR: A Multi-Class Image Dataset for Computer Aided Gastrointestinal Disease Detection,” MMSys 2017, [doi:10.1145/3083187.3083212](https://doi.org/10.1145/3083187.3083212). [Terms of use](https://datasets.simula.no//kvasir/).
