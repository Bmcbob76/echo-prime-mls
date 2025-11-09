"""
FOUNDATION EKM HARVESTER - MATH & BASIC KNOWLEDGE
Dual-GPU configuration for comprehensive foundation harvesting
Authority Level 11.0
Commander Bobby Don McWilliams II
"""

# FOUNDATION KNOWLEDGE CATEGORIES - 50 DOMAINS
FOUNDATION_CATEGORIES = {
    # ========== MATHEMATICS (15 DOMAINS) ==========
    "arithmetic_fundamentals": [
        "addition", "subtraction", "multiplication", "division",
        "fractions", "decimals", "percentages", "ratios", "proportions",
        "order of operations", "PEMDAS", "number properties"
    ],
    
    "algebra_basics": [
        "variables", "equations", "linear equations", "quadratic equations",
        "polynomials", "factoring", "exponents", "radicals", "inequalities",
        "systems of equations", "absolute value", "word problems"
    ],
    
    "geometry": [
        "triangles", "circles", "rectangles", "polygons", "area",
        "perimeter", "volume", "surface area", "angles", "parallel lines",
        "perpendicular lines", "pythagorean theorem", "similar triangles"
    ],
    
    "trigonometry": [
        "sine", "cosine", "tangent", "unit circle", "radians",
        "degrees", "trigonometric identities", "law of sines",
        "law of cosines", "inverse trig", "trig equations", "trig graphs"
    ],
    
    "calculus_fundamentals": [
        "limits", "derivatives", "integrals", "chain rule", "product rule",
        "quotient rule", "optimization", "related rates", "area under curve",
        "fundamental theorem", "differentiation", "integration techniques"
    ],
    
    "statistics_basics": [
        "mean", "median", "mode", "range", "standard deviation",
        "variance", "probability", "normal distribution", "z-scores",
        "correlation", "regression", "hypothesis testing", "confidence intervals"
    ],
    
    "probability_theory": [
        "combinations", "permutations", "independent events", "dependent events",
        "conditional probability", "bayes theorem", "expected value",
        "probability distributions", "random variables", "sample space"
    ],
    
    "linear_algebra": [
        "matrices", "vectors", "determinants", "eigenvalues", "eigenvectors",
        "matrix multiplication", "matrix inverse", "linear transformations",
        "dot product", "cross product", "vector spaces", "basis"
    ],
    
    "number_theory": [
        "prime numbers", "composite numbers", "GCD", "LCM",
        "modular arithmetic", "divisibility", "factors", "multiples",
        "prime factorization", "Euclidean algorithm", "Fermat's theorem"
    ],
    
    "discrete_math": [
        "sets", "logic", "proofs", "combinatorics", "graph theory",
        "algorithms", "recursion", "sequences", "series", "mathematical induction",
        "Boolean algebra", "relations", "functions"
    ],
    
    "differential_equations": [
        "first order DE", "second order DE", "separable equations",
        "linear DE", "exact equations", "integrating factors",
        "Laplace transform", "system of DE", "numerical methods"
    ],
    
    "complex_numbers": [
        "imaginary numbers", "complex plane", "polar form",
        "Euler's formula", "complex conjugate", "De Moivre's theorem",
        "complex roots", "complex functions", "magnitude", "argument"
    ],
    
    "mathematical_logic": [
        "truth tables", "logical operators", "propositions", "predicates",
        "quantifiers", "proof techniques", "direct proof", "indirect proof",
        "contradiction", "contrapositive", "mathematical reasoning"
    ],
    
    "real_analysis": [
        "real numbers", "sequences", "series convergence", "continuity",
        "uniform convergence", "power series", "Taylor series",
        "Fourier series", "metric spaces", "compactness"
    ],
    
    "applied_mathematics": [
        "optimization problems", "modeling", "numerical methods",
        "finite differences", "interpolation", "approximation",
        "computational math", "mathematical software", "applied calculus"
    ],
    
    # ========== SCIENCE (10 DOMAINS) ==========
    "physics_basics": [
        "Newton's laws", "motion", "force", "energy", "momentum",
        "gravity", "friction", "work", "power", "kinematics",
        "dynamics", "projectile motion", "circular motion"
    ],
    
    "chemistry_fundamentals": [
        "atoms", "molecules", "periodic table", "chemical bonds",
        "reactions", "stoichiometry", "acids", "bases", "pH",
        "oxidation", "reduction", "ionic compounds", "covalent bonds"
    ],
    
    "biology_basics": [
        "cells", "DNA", "genetics", "evolution", "photosynthesis",
        "respiration", "mitosis", "meiosis", "ecology", "taxonomy",
        "human body", "organ systems", "homeostasis"
    ],
    
    "earth_science": [
        "geology", "plate tectonics", "rock cycle", "weather",
        "climate", "water cycle", "erosion", "fossils", "minerals",
        "earthquakes", "volcanoes", "atmospheric layers"
    ],
    
    "astronomy_basics": [
        "solar system", "planets", "stars", "galaxies", "universe",
        "moon phases", "eclipses", "seasons", "tides", "comets",
        "asteroids", "light years", "celestial objects"
    ],
    
    "electricity_electronics": [
        "voltage", "current", "resistance", "Ohm's law", "circuits",
        "series", "parallel", "power", "conductors", "insulators",
        "capacitors", "inductors", "AC", "DC", "semiconductors"
    ],
    
    "thermodynamics": [
        "temperature", "heat", "entropy", "enthalpy", "laws of thermodynamics",
        "heat transfer", "thermal expansion", "phase changes",
        "specific heat", "thermal equilibrium", "heat engines"
    ],
    
    "waves_optics": [
        "wave properties", "frequency", "wavelength", "amplitude",
        "reflection", "refraction", "diffraction", "interference",
        "light", "lenses", "mirrors", "electromagnetic spectrum"
    ],
    
    "environmental_science": [
        "ecosystems", "biodiversity", "pollution", "conservation",
        "renewable energy", "sustainability", "carbon cycle",
        "greenhouse effect", "deforestation", "endangered species"
    ],
    
    "human_anatomy": [
        "skeletal system", "muscular system", "nervous system",
        "circulatory system", "respiratory system", "digestive system",
        "immune system", "endocrine system", "organs", "tissues"
    ],
    
    # ========== GENERAL KNOWLEDGE (10 DOMAINS) ==========
    "world_history": [
        "ancient civilizations", "medieval period", "Renaissance",
        "industrial revolution", "world wars", "cold war",
        "major empires", "historical figures", "important dates",
        "cultural movements", "historical events"
    ],
    
    "us_history": [
        "colonial America", "American Revolution", "Constitution",
        "Civil War", "westward expansion", "Great Depression",
        "civil rights movement", "presidents", "founding fathers",
        "important amendments", "major wars"
    ],
    
    "world_geography": [
        "continents", "oceans", "countries", "capitals", "mountains",
        "rivers", "deserts", "climate zones", "population",
        "natural resources", "political geography", "cultural regions"
    ],
    
    "economics_basics": [
        "supply and demand", "market", "capitalism", "socialism",
        "GDP", "inflation", "unemployment", "monetary policy",
        "fiscal policy", "trade", "banking", "investments"
    ],
    
    "government_civics": [
        "democracy", "republic", "constitution", "branches of government",
        "checks and balances", "voting", "citizenship", "rights",
        "responsibilities", "political systems", "rule of law"
    ],
    
    "literature_basics": [
        "genres", "poetry", "fiction", "non-fiction", "literary devices",
        "themes", "characters", "plot", "setting", "point of view",
        "symbolism", "allegory", "major authors", "classic works"
    ],
    
    "language_arts": [
        "grammar", "punctuation", "parts of speech", "sentence structure",
        "writing process", "paragraph structure", "thesis statement",
        "essay types", "citation", "plagiarism", "reading comprehension"
    ],
    
    "art_history": [
        "art movements", "famous artists", "techniques", "mediums",
        "Renaissance art", "modern art", "impressionism", "cubism",
        "abstract art", "sculpture", "architecture styles"
    ],
    
    "music_theory_basics": [
        "notes", "scales", "chords", "rhythm", "tempo", "melody",
        "harmony", "key signatures", "time signatures", "intervals",
        "musical notation", "dynamics", "instruments"
    ],
    
    "health_wellness": [
        "nutrition", "exercise", "sleep", "stress management",
        "mental health", "disease prevention", "hygiene",
        "healthy habits", "vitamins", "minerals", "first aid"
    ],
    
    # ========== PRACTICAL KNOWLEDGE (15 DOMAINS) ==========
    "basic_computer_skills": [
        "operating systems", "file management", "internet basics",
        "email", "word processing", "spreadsheets", "presentations",
        "keyboard shortcuts", "troubleshooting", "internet safety"
    ],
    
    "digital_literacy": [
        "online research", "search engines", "evaluating sources",
        "digital citizenship", "social media", "online privacy",
        "cybersecurity basics", "digital footprint", "phishing"
    ],
    
    "basic_programming": [
        "algorithms", "loops", "conditionals", "variables", "functions",
        "data types", "debugging", "problem solving", "pseudocode",
        "flowcharts", "basic syntax", "programming concepts"
    ],
    
    "personal_finance": [
        "budgeting", "saving", "investing", "credit", "debt management",
        "taxes", "retirement planning", "insurance", "banking",
        "compound interest", "financial goals", "emergency fund"
    ],
    
    "time_management": [
        "prioritization", "goal setting", "scheduling", "planning",
        "productivity", "organization", "task management",
        "avoiding procrastination", "time tracking", "efficiency"
    ],
    
    "study_skills": [
        "note taking", "reading strategies", "test preparation",
        "memory techniques", "active learning", "study schedules",
        "concentration", "learning styles", "exam strategies"
    ],
    
    "critical_thinking": [
        "logical reasoning", "problem solving", "decision making",
        "analyzing arguments", "identifying bias", "evaluating evidence",
        "drawing conclusions", "cause and effect", "deductive reasoning"
    ],
    
    "communication_skills": [
        "active listening", "public speaking", "written communication",
        "verbal communication", "non-verbal communication", "presentation skills",
        "persuasion", "negotiation", "conflict resolution", "feedback"
    ],
    
    "basic_home_maintenance": [
        "plumbing basics", "electrical safety", "painting", "cleaning",
        "tool use", "minor repairs", "preventive maintenance",
        "troubleshooting", "HVAC basics", "home safety"
    ],
    
    "cooking_basics": [
        "knife skills", "cooking methods", "measurements", "food safety",
        "basic recipes", "nutrition basics", "meal planning",
        "kitchen equipment", "seasoning", "ingredient substitutions"
    ],
    
    "auto_maintenance": [
        "oil changes", "tire pressure", "fluid checks", "battery care",
        "brake basics", "warning lights", "basic troubleshooting",
        "preventive maintenance", "winter preparation", "fuel efficiency"
    ],
    
    "first_aid_basics": [
        "CPR", "choking", "bleeding control", "burns", "fractures",
        "shock", "emergency response", "wound care", "heat exhaustion",
        "hypothermia", "allergic reactions", "poisoning"
    ],
    
    "gardening_basics": [
        "soil types", "planting", "watering", "sunlight needs", "composting",
        "pest control", "pruning", "fertilizing", "seasons", "plant care",
        "common plants", "garden tools", "container gardening"
    ],
    
    "job_search_skills": [
        "resume writing", "cover letters", "job applications", "networking",
        "interview preparation", "job search strategies", "professional image",
        "career planning", "salary negotiation", "follow-up"
    ],
    
    "basic_law_rights": [
        "consumer rights", "tenant rights", "employment rights", "contracts",
        "small claims court", "intellectual property", "privacy rights",
        "legal documents", "when to seek legal help", "basic legal terms"
    ]
}

# GPU Configuration
GPU_0_TOPICS = [
    # Math-heavy topics for GPU 0
    "arithmetic_fundamentals", "algebra_basics", "geometry", "trigonometry",
    "calculus_fundamentals", "statistics_basics", "probability_theory",
    "linear_algebra", "number_theory", "discrete_math",
    "differential_equations", "complex_numbers", "mathematical_logic",
    "real_analysis", "applied_mathematics",
    # Science topics
    "physics_basics", "chemistry_fundamentals", "thermodynamics",
    "waves_optics", "electricity_electronics"
]

GPU_1_TOPICS = [
    # General knowledge and practical topics for GPU 1
    "biology_basics", "earth_science", "astronomy_basics",
    "environmental_science", "human_anatomy",
    "world_history", "us_history", "world_geography",
    "economics_basics", "government_civics",
    "literature_basics", "language_arts", "art_history",
    "music_theory_basics", "health_wellness",
    "basic_computer_skills", "digital_literacy", "basic_programming",
    "personal_finance", "time_management", "study_skills",
    "critical_thinking", "communication_skills", "basic_home_maintenance",
    "cooking_basics", "auto_maintenance", "first_aid_basics",
    "gardening_basics", "job_search_skills", "basic_law_rights"
]

# Paths
RAW_OUTPUT = "P:/ECHO_PRIME/MLS_CLEAN/ekm_output/foundation"
ORGANIZED = "M:/MEMORY_ORCHESTRATION/L9_EKM/FOUNDATION"
PROGRESS_FILE = "M:/MEMORY_ORCHESTRATION/FOUNDATION_HARVEST_PROGRESS.json"

# Target EKMs per domain
EKMS_PER_DOMAIN = 600  # 50 domains x 600 = 30,000 foundation EKMs
