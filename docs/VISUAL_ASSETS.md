# Visual Assets

<div align="center">

<img src="../assets/logo.svg" alt="Legal Document Analyzer logo" width="160"/>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)
![Markdown](https://img.shields.io/badge/Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)

</div>

## Pipeline

![Analysis pipeline](../assets/pipeline.svg)

| Stage | Logo | What happens |
|---|---|---|
| Document | ![Markdown](https://img.shields.io/badge/-Markdown-000000?style=flat&logo=markdown&logoColor=white) | Contract text is split into clauses |
| Classify | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat&logo=python&logoColor=white) | 16 clause types with confidence scores |
| Risk and entities | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat&logo=python&logoColor=white) | 16 risk rules, score 0-100, parties/dates/amounts |
| Validate | ![GitHub](https://img.shields.io/badge/-GitHub-181717?style=flat&logo=github&logoColor=white) | Missing clauses, placeholders, signature block |
| Report | ![JSON](https://img.shields.io/badge/-JSON-000000?style=flat&logo=json&logoColor=white) ![HTML5](https://img.shields.io/badge/-HTML5-E34F26?style=flat&logo=html5&logoColor=white) | Text, Markdown, HTML and JSON reports |

The logo and pipeline are local SVG files in `assets/`, so they render
without depending on an external image service. This tool surfaces
patterns for human review; it is not legal advice.
