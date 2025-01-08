import sys
from pulp import *
from collections import defaultdict

def solver():
    lines = sys.stdin.read().split('\n')

    # Ler a primeira linha
    n, m, t = map(int, lines[0].split())

    # Se não houver crianças
    if t == 0:
        print("0")
        return None

    factories = {} # dados de cada fábrica
    valid_factories = set() # stock > 0

    # Ler as línhas das fábricas
    for i in range(1, n + 1):
        factory_id, country_id, max_stock = map(int, lines[i].split())
        # Guardar apenas as fábricas válidas
        if max_stock > 0:
            factories[factory_id - 1] = (country_id - 1, max_stock)
            valid_factories.add(factory_id - 1)

    # Ler as linhas dos países
    countries = {}
    for i in range(n + 1, n + m + 1):
        country_id, max_export, min_import = map(int, lines[i].split())
        countries[country_id - 1] = (max_export, min_import)

    # Ler os pedidos das crianças
    requests = {} # pedidos de cada criança
    relevant_countries = set() # países
    filtered_factories = set() # fábricas válidas de onde são pedidos brinquedos
    factory_requests = defaultdict(list)
    all_requests = [] 
    
    exports =  defaultdict(list) # pares k, f de exportações de cada país
    country_deliveries = defaultdict(list) # pares k, f de entregas em cada país

    for i in range(n + m + 1, n + m + t + 1):
        info = list(map(int, lines[i].split()))
        child_id = info[0] - 1
        country_id = info[1] - 1
        factories_requested = [] 
        
        for f in info[2:]:
            if f - 1 in valid_factories: 
                factories_requested.append(f - 1)
                filtered_factories.add(f - 1)

                factory_requests[f - 1].append((child_id, f - 1))
                all_requests.append((child_id, f - 1))

                # Adicionar à lista de exportações ou entregas no país
                f_country = factories[f-1][0]
                if f_country != country_id:
                    exports[f_country].append((child_id, f - 1))
                country_deliveries[country_id].append((child_id, f - 1))

        requests[child_id] = factories_requested
        relevant_countries.add(country_id)

    # Initialize optimization problem
    problem = LpProblem("Christmas_Gifts", LpMaximize)

    # Define as variáveis de decisão (1 se a crainça k recebe da fábria f)
    x = {
        (k, f): LpVariable(f"x_{k}_{f}", cat="Binary")
        for k, f in all_requests
    }

    # Objetivo: maximizar crianças felizes
    problem += lpSum(x.values())

    # Restrição 1: Cada criança recebe apenas um brinquedo
    for k, reqs in requests.items():
        problem += lpSum(x[k, f] for f in reqs) <= 1

    # Restrição 2: Stock máximo de cada fábrica
    for f in filtered_factories:
        max_stock = factories[f][1]
        problem += lpSum(x[k, f] for k, f in factory_requests[f]) <= max_stock

    for country_id, (max_export, min_import) in countries.items():
        # Restrição 3: Máximo de exportações por país
        problem += lpSum(
            x[k, f]
            for k, f in exports[country_id]
        ) <= max_export

        # Restrição 4: Mínimo de entregas por país
        if country_id not in relevant_countries: continue
        problem += lpSum(
            x[k, f] 
            for k, f in country_deliveries[country_id]
        ) >= min_import


    # Resolver o problema
    status = problem.solve(PULP_CBC_CMD(msg=False))
    print(int(problem.objective.value()) if status == 1 else -1)

solver()