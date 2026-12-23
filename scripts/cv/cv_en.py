"""
Write cv/cv-en.html from cv/cv-fr.html (same layout, English text).

    python scripts/cv/cv_en.py && python scripts/cv/build_cv.py

Every French string must be found: after editing the French CV, update the pair here
(the script stops and names the strings it could not find).
"""
import argparse, pathlib, re, sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
ap.parse_args()

root = pathlib.Path(__file__).resolve().parents[2] / "cv"
s = (root / "cv-fr.html").read_text(encoding="utf-8")
T = [
    ('<html lang="fr">', '<html lang="en">'),
    ('<title>CV Mohamed Aziz BEN HAHA</title>', '<title>Resume Mohamed Aziz BEN HAHA</title>'),
    ('Ingénieur Cloud &amp; DevOps — Spécialisation Intelligence Artificielle<br>Formateur Professionnel et Universitaire',
     'Cloud &amp; DevOps Engineer — Artificial Intelligence Specialization<br>Professional and University Trainer'),
    ('<h2>PROFIL</h2>', '<h2>PROFILE</h2>'),
    ("- Ingénieur Cloud et DevOps (CKA, AWS Solutions Architect, AWS SysOps)",
     "- Cloud and DevOps Engineer (CKA, AWS Solutions Architect, AWS SysOps)"),
    ("- Doctorant en IA appliquée aux systèmes embarqués et à l'IoT",
     "- PhD candidate in AI applied to embedded systems and IoT"),
    ("- Expérience en infrastructure de production (Ooredoo, freelance), automatisation DevSecOps, et développement de solutions IA (RAG, computer vision, modèles prédictifs)",
     "- Experience in production infrastructure (Ooredoo, freelance), DevSecOps automation, and AI solution development (RAG, computer vision, predictive models)"),
    ('- Formateur certifié ayant délivré plus de <span class="nw">1 000</span> heures de formation Cloud, DevOps et IA auprès d\'entreprises',
     '- Certified trainer with <span class="nw">1,000+</span> hours of Cloud, DevOps and AI training delivered to companies'),
    ('<h2>EXPÉRIENCE</h2>', '<h2>EXPERIENCE</h2>'),
    ('Formateur Cloud, DevOps &amp; Intelligence Artificielle', 'Cloud, DevOps &amp; Artificial Intelligence Trainer'),
    ('ANETI - Bureau Emploi et Travail Indépendant', 'ANETI - Employment and Self-Employment Office'),
    ("<b>Programme IA de bout en bout (150h)</b> : formation de binômes d'apprenants de zéro jusqu'à la conception de modèles entraînés sur des jeux de données réels, avec soutenance devant jury. Un projet d'un binôme (modèle prédictif d'aide à la décision boursière) a été repéré par la BNA pour un développement ultérieur.",
     "<b>End-to-end AI programme (150h)</b>: trained learner pairs from zero to designing models trained on real datasets, defended before a jury. One pair's project (a predictive model for stock-market decision support) was picked up by BNA bank for further development."),
    ("<b>Cloud AWS (100h)</b> : préparation aux certifications Cloud Practitioner, Developer, Solutions Architect",
     "<b>AWS Cloud (100h)</b>: preparation for the Cloud Practitioner, Developer and Solutions Architect certifications"),
    ("Refondu intégralement l'infrastructure serveur et les configurations système de deux startups ne disposant d'aucun processus DevOps structuré.",
     "Rebuilt the entire server infrastructure and system configuration of two startups that had no structured DevOps process."),
    ("Standardisé les workflows de déploiement, remplaçant des pratiques individuelles fragmentées par un pipeline unifié.",
     "Standardized deployment workflows, replacing fragmented individual practices with a single unified pipeline."),
    ("Conçu l'architecture serveur de bout en bout pour soutenir la croissance des équipes techniques.",
     "Designed the end-to-end server architecture to support the growth of the engineering teams."),
    ('<h3>Ingénieur DevOps</h3>', '<h3>DevOps Engineer</h3>'),
    ("Recruté initialement comme développeur JEE, promu vers une fonction DevOps après la mise en place de pipelines CI/CD (Jenkins, Docker, SonarQube, JUnit, Git) validés par l'équipe cliente allemande.",
     "Hired as a JEE developer, promoted to a DevOps role after building CI/CD pipelines (Jenkins, Docker, SonarQube, JUnit, Git) approved by the German client team."),
    ("Conçu et déployé des pipelines de déploiement automatisés, garantissant des mises à jour logicielles cohérentes sur l'ensemble des environnements.",
     "Designed and deployed automated deployment pipelines, ensuring consistent software updates across all environments."),
    ("Documenté les phases de développement pour faciliter la maintenance future.",
     "Documented the development phases to ease future maintenance."),
    ("Automatisé des tâches répétitives, augmentant la productivité de l'équipe.",
     "Automated repetitive tasks, increasing team productivity."),
    ('<h3>Formateur Cloud et DevOps</h3>', '<h3>Cloud and DevOps Trainer</h3>'),
    ('<h3>Stagiaire Cloud &amp; DevOps</h3>', '<h3>Cloud &amp; DevOps Intern</h3>'),
    ('Ooredoo Tunisie', 'Ooredoo Tunisia'),
    ('NFS · Virtualisation ·', 'NFS · Virtualization ·'),
    ("Conçu et déployé des tableaux de bord de supervision opérationnelle pour le monitoring quotidien de la plateforme.",
     "Designed and deployed operational monitoring dashboards for daily platform supervision."),
    ("Créé des plans d'architecture garantissant la haute disponibilité, le failover et la sauvegarde des systèmes critiques.",
     "Created architecture plans ensuring high availability, failover and backup of critical systems."),
    ("Développé un outil d'automatisation de plans de contingence pour contenir les incidents en l'absence d'un ingénieur sur site.",
     "Built a contingency-plan automation tool to contain incidents when no engineer is on site."),
    ("<h2>ENCADREMENT DE PROJETS DE FIN D'ÉTUDES (PFE)</h2>", "<h2>FINAL-YEAR PROJECT SUPERVISION</h2>"),
    ("Outil intelligent d'automatisation de la réponse aux incidents de sécurité pour l'Institut Pasteur de Tunis : détection des menaces, application autonome de scénarios de réponse prédéfinis, recommandation de mesures correctives et génération de guides détaillés de remédiation.",
     "Intelligent security incident response automation tool for Institut Pasteur de Tunis: threat detection, autonomous execution of predefined response playbooks, corrective-action recommendations and detailed remediation guides."),
    ("Outil de détection de maladies des plantes par vision par ordinateur, à partir de photographies de feuilles - projet actuellement en phase de transformation en startup avec l'accompagnement du Ministère de l'Agriculture.",
     "Computer-vision plant disease detection from leaf photographs - currently being turned into a startup with support from the Ministry of Agriculture."),
    ("Développé une application de gestion de stock incluant un module d'automatisation contactant directement les fournisseurs en cas de rupture, pour un établissement vétérinaire - projet déployé.",
     "Inventory management application with an automation module that contacts suppliers directly when stock runs out, for a veterinary practice - deployed."),
    ('<h2>PROJETS</h2>', '<h2>PROJECTS</h2>'),
    ("<h3>Life OS — Système d'exploitation personnel</h3>", "<h3>Life OS — Personal operating system</h3>"),
    ("<b>PWA · LLM · Saisie vocale · Netlify Functions · Synchronisation cloud</b>",
     "<b>PWA · LLM · Speech input · Netlify Functions · Cloud sync</b>"),
    ("Système d'exploitation personnel : une phrase tapée ou dictée est transformée par une IA en actions validées, avec annulation en un geste.",
     "A personal operating system: one typed or spoken sentence is turned by an AI into validated actions, with one-tap undo."),
    ("5 applications modulaires partageant une même clé de synchronisation : LifeBalance (finances), LifeVogue (garde-robe), LifeFlex (entraînement), LifeGrowth (apprentissage) et LifeJournal (notes).",
     "5 modular apps sharing one sync key: LifeBalance (finance), LifeVogue, LifeFlex (training), LifeGrowth (learning) and LifeJournal (notes)."),
    ("LifeBalance lit revenus et dépenses (photo des reçus), analyse et conseille, et trace depuis votre comportement le chemin le plus court vers un objectif financier, pour corriger vos habitudes d'argent.",
     "LifeBalance reads income and spending (photograph receipts), analyses and advises, and plots the shortest path from your own behaviour to a financial goal, to fix money habits."),
    ("<h3>Create Life — Vie artificielle, élevée et non programmée</h3>", "<h3>Create Life — Artificial life, raised not programmed</h3>"),
    ("<b>Python · Ollama · Embeddings/RAG · Auto-réécriture du code · pytest</b>",
     "<b>Python · Ollama · Embeddings/RAG · Self-rewriting code · pytest</b>"),
    ("Vie artificielle expérimentale tournant en local : un petit esprit (Ollama, CPU) né sans rien savoir, qui parle et se souvient d'un sommeil à l'autre — journal, mémoires fondatrices, « îlots » d'identité.",
     "An experimental artificial life running locally: a small mind (Ollama, CPU) born knowing nothing, that talks and remembers across sleep — a journal, core memories, identity 'islands'."),
    ("Curiosité et volonté propres : il choisit ses sujets, lit le web de lui-même, se forge des opinions et les soulève, peut contredire ou refuser ; rappel par le sens, sources à l'appui, pour ancrer ses réponses.",
     "Its own curiosity and will: it picks its own topics, reads the web on its own, forms and raises its own opinions, and can disagree or decline; recall by meaning, backed by sources, grounds its replies."),
    ("Auto-évolution : dans ses fenêtres d'éveil il réécrit une part bornée de son propre code et en juge lui-même le résultat ; un gardien hors de sa portée restaure toute version qui le casse. Noyau de principes inaltérable, arrêt d'urgence réservé au propriétaire, legacy par export en fichiers simples. Non conscient, sans faux-semblant.",
     "Self-evolution: in its waking windows it rewrites a bounded part of its own code and judges the result itself; a guardian beyond its reach restores any change that breaks it. An immutable core of principles, an owner-only kill switch, legacy through a plain-file export. Not sentient, and no pretence of it."),
    ("<h3>Thesis ecosystem — Outils pour tout le parcours doctoral</h3>",
     "<h3>Thesis ecosystem — Tools for the whole PhD journey</h3>"),
    ("4 outils connectés pour étudiants et encadrants : trouver un sujet et un encadrant, publier la thèse, interroger ses propres sources et mener la recherche ; microservices déployés sur Kubernetes avec Helm, 3 dépôts open source.",
     "4 connected tools for students and supervisors: find a subject and a supervisor, publish the thesis, question your own sources and run the research; microservices deployed on Kubernetes with Helm, 3 open-source repositories."),
    ("ThesisVault (bibliothèque avec une page par chercheur) et ThesisMatcher (propositions de sujets, candidatures suivies de « en attente » à « acceptée », NextAuth).",
     "ThesisVault (a library with a page per researcher) and ThesisMatcher (subject proposals, applications tracked from pending to accepted, NextAuth)."),
    ("ThesisLens : application de bureau RAG interrogeant vos propres fichiers en langage naturel, réponses citées à la page et au passage — RAGAS Faithfulness ≥ 0,82 sur 50 questions de test, latence &lt; 6 s (95e percentile), architecture zéro coût.",
     "ThesisLens: a RAG desktop app that queries your own files in natural language, with answers cited to the page and passage — RAGAS Faithfulness ≥ 0.82 on a 50-question test set, latency &lt; 6 s (95th percentile), zero-cost architecture."),
    ('<h2>ÉTUDES</h2>', '<h2>EDUCATION</h2>'),
    ('<h3>Thèse de Doctorat (Machine Learning)</h3>', '<h3>PhD (Machine Learning)</h3>'),
    ('11/2024 - Présent', '11/2024 - Present'),
    ('<h3>Ingénieur Cloud Computing et DevOps</h3>', '<h3>Engineering Degree, Cloud Computing and DevOps</h3>'),
    ('<h3>Médecine</h3>', '<h3>Medicine</h3>'),
    ('FMT - Faculté De Médecine De Tunis', 'FMT - Faculty of Medicine of Tunis'),
    ('<h2>LANGUES</h2>', '<h2>LANGUAGES</h2>'),
    ('<div>Arabe <span class="yr">· Native</span></div>', '<div>Arabic <span class="yr">· Native</span></div>'),
    ('<div>Anglais <span class="yr">· Avancé - IELTS 7.5</span></div>', '<div>English <span class="yr">· Advanced - IELTS 7.5</span></div>'),
    ('<div>Français <span class="yr">· Avancé - DALF C1</span></div>', '<div>French <span class="yr">· Advanced - DALF C1</span></div>'),
    ('<li><b>Publié :</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. « A Systematic Review of Industrial IoT Anomaly Detection and the Forensic Interpretability Gap ». <i>Electronics</i> 15(11):2240, MDPI, 2026. DOI <a href="https://doi.org/10.3390/electronics15112240">10.3390/electronics15112240</a>.</li>',
     '<li><b>Published:</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. “A Systematic Review of Industrial IoT Anomaly Detection and the Forensic Interpretability Gap”. <i>Electronics</i> 15(11):2240, MDPI, 2026. DOI <a href="https://doi.org/10.3390/electronics15112240">10.3390/electronics15112240</a>.</li>'),
    ('<li><b>En évaluation :</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. « Auditing labelled water datasets before training and comparing anomaly detectors: label recomputability, event sufficiency and measurement plausibility ». <i>Earth Science Informatics</i>, Springer, 2026.</li>',
     '<li><b>Under review:</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. “Auditing labelled water datasets before training and comparing anomaly detectors: label recomputability, event sufficiency and measurement plausibility”. <i>Earth Science Informatics</i>, Springer, 2026.</li>'),
    ('<li><b>En évaluation :</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. « Inspect a model before deploying it: explanation and stress tests on real labelled environmental data ». <i>Environmental Modelling &amp; Software</i>, Elsevier, 2026.</li>',
     '<li><b>Under review:</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. “Inspect a model before deploying it: explanation and stress tests on real labelled environmental data”. <i>Environmental Modelling &amp; Software</i>, Elsevier, 2026.</li>'),
    ('<li><b>En évaluation :</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. « Authentic but Wrong: Measurement Integrity for a Microbial-Fuel-Cell Water-Sensing Node ». <i>WISTP 2027</i>, article court de conférence, 2026.</li>',
     '<li><b>Under review:</b> M. A. BEN HAHA, A. Bohli, N. Haddour, R. Bouallegue. “Authentic but Wrong: Measurement Integrity for a Microbial-Fuel-Cell Water-Sensing Node”. <i>WISTP 2027</i>, short conference paper, 2026.</li>'),
]
missing = [a[:70] for a, _ in T if a not in s]
if missing:
    sys.exit(f"French strings not found in cv-fr.html: {missing}")
for a, b in T:
    s = s.replace(a, b)
(root / "cv-en.html").write_text(s, encoding="utf-8")
body = re.sub(r"(?s)<svg.*?</svg>|<script.*?</script>", "", s)
print("accented words left:", sorted(set(re.findall(r"\w*[éèàùçêôÉ]\w*", body))))
