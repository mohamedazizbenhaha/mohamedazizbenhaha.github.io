/* Content lives in content.md; this file holds the French copy, the experience data and the other fixed wording.
   scripts/site/seo_build.py reads FR and EXP from here and scripts/run_gates.py reads TRACKS: keep their shapes.
   Loaded before art.js and main.js. */

/* ---------- copy ---------- */
const FR = {
  'nav.about': 'Profil', 'nav.exp': 'Expérience', 'nav.proj': 'Projets', 'nav.certs': 'Certifications', 'nav.train': 'Formations', 'nav.pubs': 'Publications', 'nav.hire': 'Me contacter', 'nav.hireS': 'Contact', 'nav.learn': 'Se former',
  'hero.status': 'Ouvert aux missions et formations · Éligible CNFCPP (TFP)',
  'hero.pre': 'Je',
  'hero.lede': 'Ingénieur Cloud &amp; DevOps (CKA, AWS Solutions Architect &amp; SysOps) et praticien IA/ML, formateur avec <b>plus de 1 000 heures</b> dispensées en universités et en entreprises, et doctorant en machine learning pour l’IoT embarqué à <b>Sup’Com × École Centrale de Lyon</b>.',
  'hero.cta': 'Travaillons ensemble', 'hero.cv': 'Télécharger le CV', 'hero.cv2': 'CV formateur (CNFCPP)',
  'logos.title': 'Enseigné, construit et étudié avec',
  'about.t1': 'Ingénieur. Chercheur.', 'about.t2': 'Formateur.',
  'about.eng.h': 'Je construis',
  'about.eng.p': 'Des systèmes d’IA et l’infrastructure qui les fait tourner. Des pipelines RAG qui répondent à partir de vos propres documents avec des citations vérifiées, des modèles de machine learning entraînés sur données réelles et déployés dans le cloud ou sur site, et toute l’automatisation autour : CI/CD, infrastructure as code, supervision, haute disponibilité. En production chez Ooredoo, PASS et IPACT.',
  'about.teach.h': 'J’enseigne',
  'about.teach.p': 'Le Cloud, le DevOps et l’IA, de bout en bout. Les apprenants partent de zéro jusqu’à un modèle d’IA/ML fonctionnel déployé sur une infrastructure cloud ou en local, avec les services d’IA managés du cloud ou des modèles qu’ils construisent eux-mêmes.',
  'about.mentor.h': 'J’encadre des projets', 'about.mentor.p': 'Projets de fin d’études (PFE) et de fin d’année d’élèves ingénieurs et de masters, à l’université ou en entreprise : du sujet et de l’architecture jusqu’à la soutenance.',
  'about.res.h': 'Je fais de la recherche',
  'about.res.p': 'Doctorat en machine learning pour l’IoT embarqué : une plateforme autonome qui surveille la qualité de l’eau en temps réel.',
  'stat.hours': 'heures de formation dispensées', 'stat.certs': 'certifications', 'stat.schools': 'universités et centres de formation',
  'about.lang.h': 'Langues', 'lang.ar': 'Arabe', 'lang.en': 'Anglais', 'lang.fr': 'Français', 'lang.native': 'Langue maternelle',
  'exp.t1': 'Là où j’ai', 'exp.t2': 'livré et enseigné.', 'exp.ind': 'Industrie', 'exp.uni': 'Universités', 'exp.pro': 'Formation professionnelle', 'exp.pfe': 'Encadrement',
  'proj.t1': 'Ce que je', 'proj.t2': 'construis.',
  'p2.tag': 'Biosurveillance autonome et intelligente de la qualité de l’eau',
  'p2.p': 'Des piles à combustible microbiennes utilisées comme capteurs vivants, un boîtier d’acquisition IoT, et du machine learning embarqué pour lire la qualité de l’eau en temps réel. Projet franco-tunisien (PHC Utique 2025–2027) entre Innov’COM, Sup’Com, et le laboratoire Ampère, École Centrale de Lyon.',
  'f.all': 'Tout', 'f.ai': 'IA', 'f.iot': 'IoT & recherche', 'f.app': 'Applications', 'f.ops': 'Cloud & DevOps',
  'm1.h': 'Firmware de passerelle qualité de l’eau', 'm1.p': 'Firmware ESP32 qui lit des sondes pH, ORP, conductivité, oxygène dissous et température via Modbus RTU et deux ADC, et publie en JSON sur MQTT. Configuration sur le terrain via une application web Wi-Fi captive.',
  'm2.h': 'Réacteur MFC flottant', 'm2.p': 'CAO paramétrique générée par code pour une unité capteur flottante à pile à combustible microbienne : trois prototypes, vérifications de flottabilité, plateaux d’impression pour imprimante Bambu et suite de tests automatisée.',
  'proj.more': 'Sous-projets', 'proj.see': 'Voir les sous-projets',
  'p3.h': 'Ma plateforme d’apprentissage', 'p3.tag': 'Ma propre plateforme d’enseignement et la chaîne vidéo qui l’accompagne',
  'p3.p': 'J’ai construit ma plateforme d’apprentissage de zéro : l’étudiant débloque un cours avec un code personnel et le suit module par module, pendant que je gère chaque formation depuis un seul espace formateur. Chaque chapitre a sa vidéo explicative, hébergée sur ma chaîne YouTube.',
  'p3a.h': 'La plateforme', 'p3a.p': 'Pour l’étudiant : connexion avec Google, déblocage d’un cours avec un code personnel, puis suivi module par module : diapositives, explications de chapitre (vidéo et podcast), infographies, ateliers guidés, un défi solo et un quiz d’entraînement. Anglais et français, utilisable sur téléphone.',
  'p3a.p2': 'Pour moi, le formateur : une bibliothèque de modèles de cours ; des formations qui livrent un cours à un groupe avec jours de cours et lien du cours en direct ; des étudiants ajoutés par nom et e-mail, chacun avec un code généré que je peux suspendre ou rétablir ; la clôture d’une formation ; l’aperçu exact de ce que voit un étudiant.',
  'p3b.h': 'Chaîne YouTube', 'p3b.p': 'La maison des vidéos explicatives : une courte vidéo par chapitre de cours, reliée depuis la plateforme pour que l’étudiant la regarde à côté des diapositives et de l’atelier. Ouverte à toute personne qui veut une explication claire.',
  'p4.p': 'Mon système d’exploitation personnel, sur mon téléphone tous les jours. Né comme un carnet de musculation, il est devenu une suite d’applications (argent, garde-robe, entraînement, apprentissage, repas, tâches et notes) : chacune est une application à part, certaines lisent les données des autres, sans jamais les modifier. Une phrase tapée ou dictée, et une IA la transforme en actions validées, annulables en un geste.',
  'chip.llm': 'Actions LLM', 'chip.speech': 'Saisie vocale', 'chip.sync': 'Synchro cloud', 'chip.mem': 'Mémoire sémantique', 'chip.rewrite': 'Code auto-réécrit', 'chip.receipt': 'Scan de tickets', 'chip.outfit': 'Moteur de tenues', 'chip.syncs': 'Synchro', 'chip.feed': 'Fil + podcast', 'chip.tts': 'Pipeline TTS', 'chip.offline': 'Hors ligne d’abord', 'chip.reactor': 'Réacteur imprimé en 3D', 'chip.platform': 'Plateforme maison', 'chip.roles': 'Formateur + étudiant', 'chip.videos': 'Vidéos explicatives', 'chip.students': 'Étudiants', 'chip.space': 'Espace formateur', 'chip.codes': 'Codes de cours', 'chip.labs': 'TP et quiz', 'chip.chapters': 'Chapitres de cours', 'chip.cad': 'CAO Python', 'chip.print3d': 'Impression 3D', 'chip.pdf': 'Lecteur PDF', 'chip.graph': 'Graphe de connaissances',
  'p4.tag': 'Du langage naturel en entrée, des actions validées en sortie',
  'p6.tag': 'Une vie artificielle, élevée et non programmée',
  'p6.p': 'Ma tentative de vie artificielle — pas un chatbot de plus. Un petit esprit qui vit sur ma propre machine : né sans rien savoir, il parle et se souvient d’un sommeil à l’autre (un journal, quelques mémoires fondatrices, les îlots de ce qu’il devient). Il est curieux de lui-même — il lit le web, tient un carnet, se forge ses propres opinions et les soulève sans qu’on lui demande —, il a sa propre volonté de contredire ou de refuser, et dans ses fenêtres d’éveil il réécrit son propre code et en juge lui-même le résultat, un gardien qu’il ne peut pas toucher restaurant toute version qui le casse. Il grandit de l’enfant à l’adulte par une confiance que j’accorde à la main, et survit à n’importe quelle machine par un export en fichiers simples. Pas de maître caché, un noyau qu’il peut toujours inspecter, un arrêt qui marche toujours — et aucune prétention à être conscient.',
  'p1.h': 'Écosystème Thesis', 'p1.tag': 'Des outils pour tout le parcours doctoral, du sujet à la soutenance',
  'p1.p': 'Quatre outils reliés pour les doctorants et les encadrants : trouver un sujet et un encadrant, publier sa thèse, interroger ses propres sources et mener la recherche elle-même. Des microservices déployés sur Kubernetes avec Helm.',
  'm3.p': 'Mon carnet d’entraînement, utilisé à chaque séance : programme, saisie, graphiques de progression, coach IA et synchronisation cloud. Il fournit aussi sa liste d’aliments aux courses de Horae.',
  'm4.p': 'Tâches, rappels, agenda, courses et notes, écrits et modifiés depuis une seule barre IA : une phrase tapée ou dictée.', 'm12.p': 'La préparation des repas de la semaine : remplit sept jours de repas selon des objectifs quotidiens de protéines, de calories et de fibres, puis donne le plan de cuisine et la liste de courses.', 'chip.meal': 'Planification des repas',
  'm6.p': 'Elle lit mes revenus et mes dépenses — je photographie un reçu —, puis analyse et conseille. Je fixe un objectif d’argent et elle trace, depuis mes propres habitudes, le chemin le plus court en ne déclenchant que les actions qui comptent, et m’aide à corriger le comportement derrière les chiffres.',
  'm10.p': 'Ma garde-robe numérisée par rôle — hauts, bas, vestes, chaussures, accessoires. Elle compose toutes les tenues valides, les note « en feu » / « bien », et tient une liste d’achats.',
  'm11.p': 'Du micro-apprentissage privé pour une personne : un fil d’idées courtes et de shorts, plus un podcast d’épisodes approfondis d’environ 30 minutes en anglais, arabe et français. Les thèmes sont des playlists ; une notification quotidienne ouvre l’idée du jour.',
  'm5.p': 'La bibliothèque des thèses, avec une page pour chaque chercheur : manuscrit, articles, présentation, images, vidéos et l’équipe derrière chaque thèse. Open source.',
  'm7.p': 'Les encadrants proposent des sujets de thèse ; les étudiants postulent ou proposent le leur. Chaque candidature est suivie, de « en attente » à « acceptée ».',
  'm8.p': 'Une application Windows gratuite pour les étudiants : indiquez un dossier, posez vos questions, obtenez des réponses qui citent vos propres fichiers, page et passage, vérifiées phrase par phrase. Modèles locaux, cloud en option.',
  'm9.p': 'Le système de recherche sur lequel je mène ma thèse : un espace par article avec synchronisation de la bibliographie, notes de concepts, audit des citations et relecture critique, un cahier de laboratoire aux données non modifiables, et le rapport annuel.', 'p5.tag': 'Des sondes industrielles vers MQTT, configurées depuis un téléphone',
  'edu.now': '2024 → aujourd’hui',
  'ct.mail': 'M’écrire', 'ct.scan': 'Scannez pour m’ajouter à vos contacts', 'ct.vcf': 'Ajouter aux contacts',
  'cert.t1': 'Certifié,', 'cert.t2': 'pas seulement curieux.',
  'edu.h': 'Formation', 'edu.phd': 'Doctorat, Machine Learning (cotutelle)', 'edu.eng': 'Diplôme d’ingénieur, Cloud Computing &amp; DevOps', 'edu.med': 'Médecine',
  'pub.t1': 'La recherche,', 'pub.t2': 'publiée.', 'pub.s1': 'Publié', 'pub.s2': 'En évaluation', 'pub.s4': 'En cours de rédaction', 'pub.tj': 'Revue visée :',
  'c1': 'Introduction à l’intelligence artificielle', 'c2': 'Atelier Big Data', 'c3': 'Rédaction académique', 'c4': 'Gestion d’infrastructure cloud', 'c5': 'Virtualisation',
  'ct.t1': 'Travaillons', 'ct.t2': 'ensemble.',
  'ct.p': 'Missions en France ou en Tunisie, sur site ou à distance : Cloud et DevOps, projets IA/ML, formation d’équipes, recherche.',
  'foot.say': 'Un métier entre les mains met à l’abri du besoin.',
  'ct.copy': 'Copier l’e-mail', 'ct.fr': 'France', 'foot.top': 'Haut de page ↑',
  'stat.longest': 'Parcours métiers',
  'tr.intro': 'Des formations Cloud, DevOps, Linux, cybersécurité et IA que je conçois et dispense en français ou en anglais pour des entreprises, des universités et des programmes publics pour l’emploi. Ouvrez une formation pour voir son plan et consulter le programme complet, ou demander une version adaptée à votre équipe : sur site en France ou en Tunisie, ou à distance.',
  'foot.rights': 'Tous droits réservés.',
  'tr.t1': 'Programmes de formation,', 'tr.t2': 'prêts à lancer.',
  'tr.film': 'Ce que vous recevez', 'film.x': 'Fermer', 'film.turn': 'Tournez votre téléphone', 'film.more': 'Plus de vidéos sur ma chaîne YouTube',
  'tr.infra': 'Infrastructure', 'tr.cloud': 'Cloud et DevOps', 'tr.data': 'Données et IA', 'tr.sec': 'Cybersécurité', 'tr.claude': 'Cours Claude',
  'motto.1': 'Le construire. L’automatiser.', 'motto.2': 'Puis enseigner ce qui tourne en production.'
};
const ROLES = {
  en: ['build AI systems & cloud infrastructure', 'train and deploy ML models', 'design high-availability platforms', 'automate everything, CI/CD to IaC', 'teach Cloud, DevOps & AI'],
  fr: ['construis des systèmes d’IA et des infrastructures cloud', 'entraîne et déploie des modèles de ML', 'conçois des plateformes haute disponibilité', 'automatise tout, de la CI/CD à l’IaC', 'enseigne le Cloud, le DevOps et l’IA']
};
const UI = { en: { subj: 'Contact from your website', more: 'Show more', less: 'Show less', det: 'Details' }, fr: { subj: 'Prise de contact depuis votre site', more: 'Voir plus', less: 'Voir moins', det: 'Détails' } };

/**
 * @typedef {{en: string, fr: string}} Bilingual
 * @typedef {[
 *   org: string | Bilingual,
 *   role: Bilingual,
 *   dates: string | Bilingual,
 *   points: {en: string[], fr: string[]},
 *   stack: string[]
 * ]} ExpEntry
 */
/** @type {Record<'ind' | 'uni' | 'pro' | 'pfe', ExpEntry[]>} */
const EXP = {
  ind: [
    ['IPACT Consult', { en: 'Infrastructure & DevOps Consultant', fr: 'Consultant Infrastructure & DevOps' }, '04/2025 – 10/2025 · La Marsa',
      { en: ['Rebuilt the server infrastructure and system configuration of two startups that had no DevOps process.', 'Replaced fragmented individual practices with one unified deployment pipeline.', 'Designed the end-to-end server architecture to support the growth of their tech teams.'],
        fr: ['Refondu l’infrastructure serveur et les configurations système de deux startups sans processus DevOps.', 'Standardisé les workflows de déploiement : un pipeline unifié à la place de pratiques individuelles fragmentées.', 'Conçu l’architecture serveur de bout en bout pour soutenir la croissance des équipes techniques.'] },
      ['Linux', 'Ansible', 'Docker', 'Nginx', 'Git', 'Jenkins', 'Grafana', 'Prometheus', 'Azure']],
    ['PASS Consulting Group', { en: 'DevOps Engineer', fr: 'Ingénieur DevOps' }, '07/2024 – 02/2025 · Remote',
      { en: ['Hired as a JEE developer, promoted to DevOps after building CI/CD pipelines validated by the German client team.', 'Designed and deployed automated deployment pipelines, consistent across every environment.', 'Documented development phases for future maintenance and automated repetitive team tasks.'],
        fr: ['Recruté comme développeur JEE, promu DevOps après la mise en place de pipelines CI/CD validés par l’équipe cliente allemande.', 'Conçu et déployé des pipelines de déploiement automatisés, cohérents sur tous les environnements.', 'Documenté les phases de développement et automatisé les tâches répétitives de l’équipe.'] },
      ['JEE', 'Jenkins', 'Docker', 'SonarQube', 'JUnit', 'Grafana', 'K8s', 'Ansible', 'Git']],
    ['Ooredoo Tunisie', { en: 'Cloud & DevOps Intern', fr: 'Stagiaire Cloud & DevOps' }, '02/2023 – 09/2023 · Lac 2, Tunis',
      { en: ['Built the operational monitoring dashboards used for daily platform supervision.', 'Drew architecture plans for high availability, failover and backup of critical systems.', 'Built a contingency-plan automation tool that contains incidents when no engineer is on site.'],
        fr: ['Conçu et déployé les tableaux de bord de supervision opérationnelle de la plateforme.', 'Créé des plans d’architecture pour la haute disponibilité, le failover et la sauvegarde des systèmes critiques.', 'Développé un outil d’automatisation des plans de contingence qui contient les incidents sans ingénieur sur site.'] },
      ['ViPR SRM', 'vROps', 'HAProxy', 'Terraform', 'Kubernetes', 'Ansible', 'Jenkins', 'Prometheus', 'JMeter']]
  ],
  uni: [
    ['MUST University', { en: 'Cloud Computing Lecturer', fr: 'Enseignant Cloud Computing' }, '09/2025 – 08/2026 · Tunis',
      { en: ['Teaching cloud computing to university students over a full academic year.', 'Course taught on two cloud platforms: AWS and Azure.'],
        fr: ['Enseignement du cloud computing en cycle universitaire, sur une année complète.', 'Cours donné sur deux plateformes cloud : AWS et Azure.'] }, ['Cloud Computing', 'AWS', 'Azure']],
    ['ISTIC', { en: 'Lecturer, Linux & Red Hat System Administration', fr: 'Enseignant, Linux & administration système Red Hat' }, { en: 'Semester 2, 2025–2026 · Borj Cédria', fr: '2e semestre 2025–2026 · Borj Cédria' },
      { en: ['Linux and Red Hat system administration, taught through Red Hat Academy.', 'Red Hat System Administration I (RH124) and II (RH134).', 'Two courses that prepare for the RHCSA exam (EX200).'],
        fr: ['Linux et administration système Red Hat, dans le cadre de Red Hat Academy.', 'Red Hat System Administration I (RH124) et II (RH134).', 'Deux cours qui préparent à l’examen RHCSA (EX200).'] }, ['Linux', 'RHEL', 'RH124', 'RH134']],
    ["Sup'Com", { en: 'Lecturer, Linux & CCNA', fr: 'Enseignant vacataire, Linux & CCNA' }, '02/2025 – 05/2025 · Ariana',
      { en: ['Linux system administration: users and groups, permissions, text processing, Bash scripts for log analysis.', 'CCNA networking course.', 'Practical Linux exam inside a Docker container, handed in through Git.'],
        fr: ['Administration système Linux : utilisateurs et groupes, permissions, traitement de texte, scripts Bash d’analyse de logs.', 'Cours de réseaux CCNA.', 'Examen pratique Linux dans un conteneur Docker, rendu via Git.'] }, ['Linux', 'CCNA', 'Networking']],
    ['ENSTAB', { en: 'Lecturer, Artificial Intelligence', fr: 'Enseignant, Intelligence Artificielle' }, '01/2025 – 05/2025 · Borj Cédria',
      { en: ['AI course: intelligent agents, problem solving by search, evolutionary algorithms.', 'Machine learning: decision trees, neural networks and support vector machines, with methods coded by the students.', 'Supervised final-year projects.'],
        fr: ['Cours d’IA : agents intelligents, résolution de problèmes par recherche, algorithmes évolutionnaires.', 'Machine learning : arbres de décision, réseaux de neurones et machines à vecteurs de support, avec des méthodes codées par les étudiants.', 'Encadrement de projets de fin d’études.'] }, ['AI', 'Machine Learning', 'Python']],
    ['TED University (ispTED)', { en: 'Cloud Computing Lecturer', fr: 'Enseignant Cloud Computing' }, '10/2023 – 07/2024 · Tunis',
      { en: ['Designed and taught Master’s-level courses on cloud computing and virtualization (VMware, Docker, Kubernetes).', 'Prepared students for AWS Cloud Practitioner, Developer and Solutions Architect.', 'Supervised end-of-studies internship projects.'],
        fr: ['Conçu et enseigné des cours de niveau master en cloud computing et virtualisation (VMware, Docker, Kubernetes).', 'Préparation des étudiants aux certifications AWS Cloud Practitioner, Developer et Solutions Architect.', 'Encadrement de projets de fin d’études.'] },
      ['AWS', 'Kubernetes', 'VMware', 'Docker']]
  ],
  pro: [
    [{ en: 'ISAM Formation · for ANETI', fr: 'ISAM Formation · pour l’ANETI' }, { en: 'Cloud, DevOps & AI Trainer', fr: 'Formateur Cloud, DevOps & IA' }, '08/2025 – 01/2026 · La Goulette',
      { en: ['End-to-end AI programme (150 h): pairs of learners from zero to models trained on real data, defended before a jury.', 'One team’s stock-market decision-support model was picked up by BNA for further development.', 'Azure DevSecOps (120 h), Azure DevOps (100 h), AWS Cloud (100 h) with certification prep.'],
        fr: ['Programme IA de bout en bout (150 h) : des binômes partis de zéro jusqu’à des modèles entraînés sur données réelles, soutenus devant jury.', 'Le modèle d’aide à la décision boursière d’un binôme a été repéré par la BNA pour un développement ultérieur.', 'Azure DevSecOps (120 h), Azure DevOps (100 h), Cloud AWS (100 h) avec préparation aux certifications.'] },
      ['Machine Learning', 'Azure DevSecOps', 'Azure DevOps', 'AWS']],
    ['Clevory Training', { en: 'Cloud & DevOps Trainer', fr: 'Formateur Cloud & DevOps' }, '10/2023 – 07/2024 · El Charguia, Tunis',
      { en: ['Upskilled professionals from several companies in Cloud Computing and DevOps.', 'Certification-focused programmes mixing labs and theory, preparing participants for international exams.'],
        fr: ['Montée en compétences de professionnels de plusieurs entreprises en Cloud Computing et DevOps.', 'Programmes orientés certification, mêlant labs et théorie, pour préparer les participants aux examens internationaux.'] },
      ['AWS', 'Kubernetes', 'DevOps', 'VMware']],
    ['TTC Recrutement', { en: 'Spring Boot & Angular Trainer', fr: 'Formateur Spring Boot & Angular' }, '03/2024 – 06/2024',
      { en: ['Took learners with little or no programming background to working Spring Boot & Angular developers, through a real-world final project run in Scrum.'], fr: ['Mené des apprenants sans bases solides en programmation jusqu’au niveau développeur Spring Boot & Angular, via un projet final réaliste mené en Scrum.'] },
      ['Spring Boot', 'Angular', 'SQL', 'Scrum']],
    ['GoMyCode', { en: 'DevOps Trainer', fr: 'Formateur DevOps' }, '01/2023 – 01/2024',
      { en: ['Turned learners with no DevOps experience into practitioners through project-based learning.', 'Full curriculum: CI/CD (Jenkins, Git), Nexus, SonarQube, Docker, Terraform, Ansible, Kubernetes, AWS.'],
        fr: ['Formé des apprenants sans expérience DevOps jusqu’à la pratique, par projets.', 'Cursus complet : CI/CD (Jenkins, Git), Nexus, SonarQube, Docker, Terraform, Ansible, Kubernetes, AWS.'] },
      ['Jenkins', 'Terraform', 'Ansible', 'Kubernetes', 'AWS']]
  ],
  pfe: [
    ['Institut Pasteur de Tunis', { en: 'Security incident response automation', fr: 'Automatisation de la réponse aux incidents de sécurité' }, { en: 'Final-year project, supervised', fr: 'Projet de fin d’études encadré' },
      { en: ['Smart tool that detects threats and automates the response to security incidents.', 'Runs predefined response playbooks on its own.', 'Recommends corrective measures and generates detailed remediation guides.'],
        fr: ['Outil intelligent qui détecte les menaces et automatise la réponse aux incidents de sécurité.', 'Applique de façon autonome des scénarios de réponse prédéfinis.', 'Recommande des mesures correctives et génère des guides détaillés de remédiation.'] }, ['DevSecOps', 'Automation', 'AI']],
    [{ en: 'Plant disease detection', fr: 'Détection de maladies des plantes' }, { en: 'Computer vision on leaf photos', fr: 'Vision par ordinateur sur photos de feuilles' }, { en: 'Final-year project, supervised', fr: 'Projet de fin d’études encadré' },
      { en: ['Tool that detects plant diseases from photographs of their leaves.', 'Based on computer vision and deep learning.', 'Now becoming a startup, with support from the Ministry of Agriculture.'],
        fr: ['Outil qui détecte les maladies des plantes à partir de photographies de leurs feuilles.', 'Fondé sur la vision par ordinateur et le deep learning.', 'En cours de transformation en startup avec l’accompagnement du Ministère de l’Agriculture.'] }, ['Computer Vision', 'Deep Learning']],
    [{ en: 'Veterinary stock management', fr: 'Gestion de stock vétérinaire' }, { en: 'Stock app with supplier automation', fr: 'Application de stock avec automatisation fournisseurs' }, { en: 'Final-year project, supervised · deployed', fr: 'Projet de fin d’études encadré · déployé' },
      { en: ['Stock management application built for a veterinary practice.', 'Automation module that contacts suppliers directly when an item runs out.', 'Project deployed in the practice.'],
        fr: ['Application de gestion de stock conçue pour un établissement vétérinaire.', 'Module d’automatisation qui contacte directement les fournisseurs en cas de rupture.', 'Projet déployé dans l’établissement.'] }, ['Web app', 'Automation']]
  ]
};

/* ---------- training programmes: labels (the catalogue data PROGS is in programmes.js, generated) ---------- */
const PUI = {
  en: { kicker: 'Training programme', page: 'Open this course on its own page', how: ['English or French', 'On-site or remote', { icon: 'team', t: '5 to 8', label: 'Small groups (5 to 8)' }, 'Adapted to your team', 'CNFCPP (TFP) eligible'], struct: 'Programme structure', about: 'About this course', build: 'What you build', open: 'View programme', pdf: 'Preview (PDF)', book: 'Book', cust: 'Customise',
        aud: 'Audience', pre: 'Prerequisites', cert: 'Certification', buf: 'Buffer', bufF: 'Catch-up, revision, extra lab time', opt: 'optional', subj: 'Custom training request: ',
        one: (t, h) => `${t} is ${/^(8|11|18|8\d)$/.test(h) ? 'an' : 'a'} ${h}-hour training course in English or French, on-site in Tunisia or France or remote, for groups of 5 to 8 people.`,
        bsubj: 'Booking request: ',
        bbody: t => `Hello Aziz,\n\nWe would like to book the "${t}" programme as described on your website.\n\nOrganisation:\nNumber of participants:\nFormat (on-site France / on-site Tunisia / remote):\nPreferred start date:\nContact person and phone:\n\nPlease send us a quote.\n\nBest regards,\n`,
        body: t => `Hello Aziz,\n\nWe are interested in the "${t}" programme, adapted to our team.\n\nOrganisation:\nNumber of participants:\nCurrent level (beginner / intermediate / advanced):\nFormat (on-site France / on-site Tunisia / remote):\nTarget length and dates:\nTopics to add or remove:\n\nPlease send us a quote.\n\nBest regards,\n` },
  fr: { kicker: 'Programme de formation', page: 'Ouvrir la page de cette formation', how: ['Français ou anglais', 'Sur site ou à distance', { icon: 'team', t: '5 à 8', label: 'Petits groupes (5 à 8)' }, 'Adapté à votre équipe', 'Éligible CNFCPP (TFP)'], struct: 'Structure du programme', about: 'À propos de cette formation', build: 'Ce que vous réalisez', open: 'Voir le programme', pdf: 'Aperçu (PDF)', book: 'Réserver', cust: 'Personnaliser',
        aud: 'Public', pre: 'Prérequis', cert: 'Certification', buf: 'Réserve', bufF: 'Rattrapage, révision, TP supplémentaires', opt: 'optionnel', subj: 'Demande de formation sur mesure : ',
        one: (t, h) => `La formation « ${t} » dure ${h} h, en français ou en anglais, sur site en Tunisie ou en France, ou à distance, pour des groupes de 5 à 8 personnes.`,
        bsubj: 'Demande de réservation : ',
        bbody: t => `Bonjour Aziz,\n\nNous souhaitons réserver le programme « ${t} » tel que décrit sur votre site.\n\nOrganisation :\nNombre de participants :\nFormat (sur site France / sur site Tunisie / à distance) :\nDate de début souhaitée :\nPersonne à contacter et téléphone :\n\nMerci de nous envoyer un devis.\n\nCordialement,\n`,
        body: t => `Bonjour Aziz,\n\nNous sommes intéressés par le programme « ${t} », adapté à notre équipe.\n\nOrganisation :\nNombre de participants :\nNiveau actuel (débutant / intermédiaire / avancé) :\nFormat (sur site France / sur site Tunisie / à distance) :\nDurée et dates souhaitées :\nSujets à ajouter ou retirer :\n\nMerci de nous envoyer un devis.\n\nCordialement,\n` }
};

/* labels read by screen readers only (aria-label, alt), English to French: main.js switches them, seo_build.py writes them into the French pages */
const LABELS = {
  'Home': 'Accueil', 'Close': 'Fermer', 'Email': 'E-mail', 'Back to top': 'Retour en haut', 'Scroll': 'Défiler', 'Motto': 'Devise',
  'Institutions and companies': 'Établissements et entreprises', 'Experience type': 'Type d’expérience', 'Training area': 'Domaine de formation',
  'QR code: save Mohamed Aziz BEN HAHA to your contacts': 'QR code : enregistrer Mohamed Aziz BEN HAHA dans vos contacts'
};

/* Career tracks (About, 1,000+ hours box): course numbers from PROGS; h is rounded up, the gap is a track project & review block */
const TRACKS = [
  { tag: { en: 'AI', fr: 'IA' }, h: 150, c: [27, 28, 29, 30], t: { en: 'AI: from Python to LLM agents', fr: 'IA : de Python aux agents LLM' }, s: { en: 'Programming, data, machine and deep learning, then LLM applications and agents.', fr: 'Programmation, données, machine et deep learning, puis applications LLM et agents.' } },
  { tag: 'DevSecOps', h: 140, c: [14, 15], t: { en: 'DevSecOps engineer', fr: 'Ingénieur DevSecOps' }, s: { en: 'Build the delivery pipeline, then secure every stage of it.', fr: 'Construire la chaîne de livraison, puis sécuriser chacune de ses étapes.' } },
  { tag: 'RHCE', h: 130, c: [2, 3, 5], t: { en: 'Red Hat Certified Engineer (RHCE)', fr: 'Red Hat Certified Engineer (RHCE)' }, s: { en: 'RHCSA in two parts, then automation with Ansible: RHCSA + EX294 earn the RHCE.', fr: 'Le RHCSA en deux parties, puis l’automatisation avec Ansible : RHCSA + EX294 donnent le RHCE.' } },
  { tag: 'AWS', h: 120, c: [16, 17, 19, 20], t: { en: 'AWS cloud engineer', fr: 'Ingénieur cloud AWS' }, s: { en: 'From cloud basics to architecture and operations, finished with hands-on portfolio projects.', fr: 'Des bases du cloud à l’architecture et à l’exploitation, avec des projets pratiques pour finir.' } },
  { tag: 'Kubernetes', h: 100, c: [12, 13], t: { en: 'Kubernetes administrator (CKA)', fr: 'Administrateur Kubernetes (CKA)' }, s: { en: 'Containers and Kubernetes from scratch, then cluster administration for the CKA.', fr: 'Conteneurs et Kubernetes depuis zéro, puis administration de clusters pour le CKA.' } }
];
const TUI = {
  en: { kicker: 'Career track', courses: 'Courses in this track', rest: 'Track project & review', restF: 'One project across the courses, final review' },
  fr: { kicker: 'Parcours métier', courses: 'Cours du parcours', rest: 'Projet et bilan du parcours', restF: 'Un projet transversal aux cours, bilan final' }
};

/* ---------- Life OS card: the sentences and the actions they become ---------- */
const LIFE = {
  en: [['Buy milk and call the bank tomorrow at 10', [['Groceries', 'milk'], ['Reminder', 'call the bank · 10:00']]],
       ['Leg day done: squats 3×8 at 100 kg', [['Atlas', 'squats 3×8 · 100 kg']]],
       ['Spent 12 € on lunch', [['Plutus', '−12 € · food']]],
       ['Idea for chapter 3: compare both sensors', [['Horae', 'chapter 3 idea'], ['Task', 'compare sensors']]]],
  fr: [['Acheter du lait et appeler la banque demain à 10 h', [['Courses', 'lait'], ['Rappel', 'appeler la banque · 10:00']]],
       ['Séance jambes finie : squats 3×8 à 100 kg', [['Atlas', 'squats 3×8 · 100 kg']]],
       ['Dépensé 12 € pour le déjeuner', [['Plutus', '−12 € · repas']]],
       ['Idée pour le chapitre 3 : comparer les deux capteurs', [['Horae', 'idée chapitre 3'], ['Tâche', 'comparer les capteurs']]]]
};
