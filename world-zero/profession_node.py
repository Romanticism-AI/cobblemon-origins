"""Shared deterministic gather claim and cadence helpers for generated datapacks."""
def claim_denial(node, objective_prefix, message):
    return (
        f'execute if score {node} {objective_prefix}owner matches 1.. '
        f'unless score {node} {objective_prefix}owner = @s {objective_prefix}id '
        f'run return run {message}'
    )

def claim_refresh(node, operation, add, ticks):
    return [operation(node,'owner','=','@s','id'),
            operation(node,'lock','=','#global','now'),add('lock',ticks,node)]

def precision(node, prefix, operation, add, early=8, late=14):
    return [
        operation('@s','delta','=','#global','now'),operation('@s','delta','-=',node,'last'),
        f'execute if score {node} {prefix}hits matches 1.. if score @s {prefix}delta matches {early}..{late} run '+add('q',1,node),
        operation(node,'last','=','#global','now'),
    ]
