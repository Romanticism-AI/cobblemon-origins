"""Side-effect-free player feedback for a geometry-proven harvest attempt."""
import json


def actionbar(message):
    return 'title @s actionbar '+json.dumps({'text':message,'color':'aqua'})


def countdown(prefix,node,deadline,clock,clock_obj,label):
    """Calculate ceil((deadline - now) / 20) in private scratch scores."""
    dest='@s '+prefix+'wait'
    return (
        f'scoreboard players operation {dest} = {node} {deadline}',
        f'scoreboard players operation {dest} -= {clock} {clock_obj}',
        f'execute if score {dest} matches ..0 run return 0',
        f'scoreboard players add {dest} 19',
        f'scoreboard players operation {dest} /= #twenty {prefix}wait',
        'title @s actionbar '+json.dumps([
            {'text':label,'color':'gold'},
            {'score':{'name':'@s','objective':prefix+'wait'}},
            {'text':'s'}]),
        'return 0',
    )
