from pathlib import Path
from zipfile import ZipFile
import sys,json
W=Path(__file__).resolve().parents[1];sys.path.insert(0,str(W/'continental'))
import main_route_rock_relief as m
A=Path(sys.argv[1]);B=Path(sys.argv[2]);assert m.h(A.read_bytes())=='7fa68850894d07093bd275c4842ba9dd2e83a494d2a0055b8649b759c1ea846a' and m.h(B.read_bytes())=='e85695635b42cbfcbb39cc98ebeaa51be62e9d12761d763e482fe9e4f0f87996'
sites={'Fulgar Storm Wheel':((2315,251),(2381,113,227),(2295,95,251),110),'Blackglass Furnace Stack':((-1153,2128),(-1208,101,2053),(-1165,121,2112),102)}
m.R=100;out={}
for name,(center,anchor,observer,expect) in sites.items():
 for p in (A,B):
  with ZipFile(p) as arc:
   raw=m.local(arc,*center);g=m.native_dry_graph(m.solids(raw));a=m.distances(g,anchor)[observer];b=m.distances(g,observer)[anchor];assert a==b==expect
 out[name]={'anchorFeet':anchor,'observerFeet':observer,'actualBeforeAfterReciprocalDrySteps':expect}
print(json.dumps({'archive':m.h(B.read_bytes()),'actualNativeDistrictApproaches':out,'runtimeActivated':False,'visualApproval':False},indent=2,sort_keys=True))
