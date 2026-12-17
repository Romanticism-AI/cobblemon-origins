"""Read-only opening itinerary driven by the actual canonical runtime flags."""

def attach(rows,fn,select,call):
    codes={'articuno':1,'zapdos':2,'moltres':3}
    item={'articuno':('Stillwing Hand Axe','Frostpine Timber','Stillwing Repair Kit','owze_dur'),
          'zapdos':('Stormkeeper Shears','Stormfern Fiber','Stormfern Wrap','owrh_uses2'),
          'moltres':('Ashford Pick','Blackglass Copper','Cistern Fitting','owrh_uses3')}
    sites={}
    gates=['execute unless score #armed owdsc_gate matches 1 run return 0',
           'execute unless score #armed owca_gate matches 1 run return 0',
           'execute unless dimension minecraft:overworld run return 0',
           'execute unless entity @s[type=minecraft:player,gamemode=adventure] run return 0']
    def text(msg,color='gray'):
        return select({'text':msg,'color':color})
    def button(label,command):
        return select(dict(text=f'[{label}]',color='aqua',clickEvent=dict(action='run_command',value=command)))
    def facts(w):
        point=', '.join(map(str,w['feet']))
        dist=w.get('steps_from_sanctuary')
        return f"{w['name']} · {point}"+(f' · {dist} dry steps from home' if type(dist) is int else '')
    for realm,n in codes.items():
        places=[x for x in rows if x['realm']==realm]
        site=next(w for w in places if w['category']=='sanctuary')
        hunt=next(w for w in places if w['category']=='hunt')
        dungeon=sorted((w for w in places if w['category']=='dungeon'),key=lambda w:w['level'])
        tool,material,part,wear=item[realm]
        sites[realm]=site
        x,y,z=site['feet']
        court=f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..1] if function origins_canonical_arrival:pad/{realm}'
        out=[*gates,f'execute unless score @s owz_realm matches {n} run return 0',
             text('Expedition Brief · '+site['name'],'gold'),
             'execute unless score @s owzp_class matches 1..6 run return run '+call('brief/class/'+realm),
             'execute unless entity @s[tag=owxt.issued] run return run '+call('brief/tool/'+realm),
             f'execute if score #{realm} owxw_gate matches 1 unless score @s owxw_r{n} matches 4 run '
             f'return run '+call('brief/service/'+realm),
             'execute if score @s '+wear+' matches 0..12 run '+select([
                 {'text':tool+' · working uses: ','color':'gray'},
                 {'score':{'name':'@s','objective':wear}}, {'text':' / 12','color':'gray'}]),
             text('Hunt approach: '+facts(hunt)),
             text('Workshop material: '+material+' → '+part),
             text('Dungeon routes · no admission or completion granted','gold')]
        if realm=='zapdos':
            out.extend([
                'execute if entity @s[tag=origins.reedglass_solo_clear] run '+
                text('Reedglass Sluice · native solo clear recorded.','green'),
                'execute if entity @s[tag=origins.reedglass_solo_debrief] run '+
                text('Reedglass Sluice · return confirmed.','green'),
                'execute unless entity @s[tag=origins.reedglass_solo_clear] run '+
                text('Reedglass Sluice · no native solo clear recorded.')])
        for w in dungeon:
            level=w['level']
            out.extend([
                f'execute if score @s owzp_lv matches {level}.. run '+text(f'Level {level} · '+facts(w),'aqua'),
                f'execute unless score @s owzp_lv matches {level}.. run '+text(f'Level {level} · {w["name"]} (level required)')])
        if realm == 'articuno':
            # An existing bend hides the return stripe from the center of
            # Runner Vault. This nearby, opt-in text guides the player without
            # repinning floors, changing admissions, or revealing it remotely.
            out.append('execute if score @s owzp_lv matches 3.. '
                       'if entity @s[x=-1771.5,y=81,z=-1055.5,distance=..4] run '+
                       text('Runner Vault: take the east aisle to the East Inspection Return. '
                            'The cyan strip comes into view after the bend.','aqua'))
        fn('brief/'+realm,*out,'return 1')
        fn('brief/class/'+realm,'execute unless score #armed owpa_gate matches 1 run return run '+
           text('Class selection is inactive in this trial.','yellow'),
           text('Choose your class at '+facts(site)),
           'execute '+court+' run '+button('Choose class','/trigger owpa_pick set 10'),'return 1')
        fn('brief/tool/'+realm,'execute unless score #armed owpa_gate matches 1 run return run '+
           text('The class and tool desks must both be active.','yellow'),
           'execute unless score #armed owxt_gate matches 1 run return run '+
           text('Starter tool issuance is inactive in this trial.','yellow'),
           text('Collect your '+tool+' at '+facts(site)+'. Leave one free inventory slot.'),
           'execute '+court+' run '+button('Claim starter tool','/trigger owxt_tool'),'return 1')
        fn('brief/service/'+realm,text('First service circuit · '+part,'gold'),
           f'execute unless score @s owxw_r{n} matches 1..3 run '+text('Accept the circuit at '+facts(site)),
           f'execute if score @s owxw_r{n} matches 1 run '+text('Follow the approach shown in the circuit journal.'),
           f'execute if score @s owxw_r{n} matches 2 run '+text('Reach the surveyed hunt margin. No battle is required.'),
           f'execute if score @s owxw_r{n} matches 3 run '+text('Return to '+facts(site)+' with the approved workshop part.'),
           button('Open current service circuit','/trigger owxw_contract'),'return 1')
    fn('brief',*gates,
       *(f'execute if score @s owz_realm matches {n} run return run '+call('brief/'+realm)
         for realm,n in codes.items()),'return 0')
