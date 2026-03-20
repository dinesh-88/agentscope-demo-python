BIG_REQUESTS = [
    """
    Team intake dump from support thread #A17:
    - "John is 25 and lives in Berlin"
    - Alice, age unknown, from Paris
    - Bob (30) - London
    - Name: Clara | Age: 22 | City: Madrid
    - David is thirty years old and lives in Rome
    - "Mia / 19 / Lisbon"
    - I met Noah yesterday. He is 41, based in Toronto.
    - Elena lives in Athens; not sure about age, maybe 28?
    - Profile=> name=Sam city=Chicago age=34
    - From Seoul, Jihoon, 27

    Notes from ops:
    keep exact names, infer missing age when possible, ignore obvious noise.
    """.strip(),
    """
    Batch upload from CRM migration ticket #B92 (mixed formatting):
    1) Ava, born in 2001, currently in Dublin
    2) Ravi - Bangalore - twenty six
    3) "Nora (31) lives in Amsterdam"
    4) user-card: Name=Leo; City=Prague; Age=?
    5) "Fatima, 29, Casablanca"
    6) "Mateo from Barcelona, age 24"
    7) legacy row => [name: Hana][age: 33][city: Osaka]
    8) "Chris - age unknown - Boston"
    9) "I think Omar is 38 and in Cairo"
    10) "Sofia / 27 / Buenos Aires"

    Reviewer comments:
    text is noisy, separators inconsistent, and some values are ambiguous.
    """.strip(),
]
