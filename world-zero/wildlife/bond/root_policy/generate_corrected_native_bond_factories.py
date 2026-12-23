import re,pathlib,sys
here=pathlib.Path(__file__).resolve().parent
s=(here/'PrivateNativeCombatInputGate.java').read_text(); enum=(here/'PrivateCombatInputScheduler.java').read_text()
roles={x:r for x,f,r,w in re.findall(r'([A-Z0-9_]+)\("(F\d+)"\s*,\s*Role\.([A-Z_]+)\s*,\s*(\d+)\)',enum)}; selected={x for x,r in roles.items() if r!='GUARDIAN_RESERVED'}
extras={'joltikThread':'VOLT','fletchlingDirect':'PASS','dreepyLane':'RETURN_LANE','croagunkDirect':'SWEEP','caterpieThread':'REEL','seedHarvest':'HARVEST','iceBeam':'NOZZLE'}
routes={t:re.findall(r'case (\w+)->Skill\.(\w+);',b) for t,b in re.findall(r'static Skill southernRoute\((\w+\.Skill) \w+\)\{([^\n]+)',s)}
out={}
for m in re.finditer(r'^    static Handler (\w+)\(MinecraftServer s,class_3218 w,class_3222 a,([^\n]*)\)\{',s,re.M):
 st=m.end(); end=s.find('\n    static ',st); b=s[st:end if end!=-1 else len(s)]; b=b[:b.find('\n    }')+6] if '\n    }' in b else b
 name,args=m.groups(); p=args.split(','); native=p[0].split()[0]; flags=[]
 if name=='southernHappinyPatchUpTRIAGE': flags=[('SOUTH_TRIAGE_WRAP',',ports.get(SouthernSupportWardBank.class,k,s,w,p,gate,original,t)')]
 elif 'southernRoute(c.skill())' in b: flags=[(k,'') for v,k in routes[native+'.Skill']]
 elif len(p)==1:
  x=re.findall(r'(?:bind(?:Southern)?\(|new BoundHandler\()Skill\.([A-Z_0-9]+)',b); assert len(x)==1,(name,x);flags=[(x[0],'')]
 elif 'southernRoute(ability)' in b: flags=[(k,','+p[1].split()[0]+'.'+v) for v,k in routes[p[1].split()[0]]]
 elif 'switch(ability)' in b:
  a=re.search(r'switch\(ability\)\{([^}]+)\}',b).group(1);tp=p[1].split()[0]
  for v,expr in re.findall(r'case (\w+)->([^;]+);',a):
   vv=expr.split('?')[-1].split(':')
   for idx,kk in enumerate(vv): flags.append((kk.removeprefix('Skill.'),','+tp+'.'+v+(','+('true' if len(vv)==2 and idx==0 else 'false') if len(p)==3 else '')))
 elif name in extras:
  q=re.search(r'==(\w+\.\w+\.\w+)\?Skill\.(\w+):Skill\.(\w+)',b);tp=p[1].split()[0];v,a,z=q.groups();flags=[(a,','+v),(z,','+tp+'.'+extras[name])]
 else: raise ValueError(name)
 for k,extra in flags:
  if k not in selected:continue
  assert k not in out,k;out[k]=(name,native,extra)
assert set(out)==selected,(sorted(selected-set(out)),sorted(set(out)-selected))
header='''package origins.partybond.root;
import java.util.*;import net.minecraft.class_3218;import net.minecraft.class_3222;import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
final class CorrectedNativeBondFactories{
 interface Ports{<T>T get(Class<T> exact,Skill k,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,int t);}
 static Map<Skill,CorrectedCombatRoster.Factory> explicit(Ports ports,Set<Skill> signed){Objects.requireNonNull(ports);Objects.requireNonNull(signed);var out=new EnumMap<Skill,CorrectedCombatRoster.Factory>(Skill.class);for(var k:signed){if(k==null||k.role==Role.GUARDIAN_RESERVED)throw new IllegalArgumentException("reserved route");out.put(k,(s,w,p,g,c,t)->adapt(ports,k,s,w,p,g,c,t));}return Map.copyOf(out);}
 private static Handler adapt(Ports ports,Skill k,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){if(k==null)return null;return switch(k){
'''
body=''.join(f' case {k}->PrivateNativeCombatInputGate.{name}(s,w,p,ports.get({native}.class,k,s,w,p,gate,original,t){extra});\n' for k,(name,native,extra) in sorted(out.items()))
footer=' default->null;};}\n}\n'
java=header+body+footer
path=here/'CorrectedNativeBondFactories.java'
if '--check' in sys.argv: assert path.read_text()==java
else:path.write_text(java)
print(f'{len(out)} finite selectable routes / {len(roles)-len(out)} reserved excluded')
