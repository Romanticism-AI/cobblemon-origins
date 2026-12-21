package origins.population.signed;
import java.util.*;
/** Read-only source registry geometry for offline exact map audit; no native imports. */
final class SignedPopulationCurrentMapGeometryRoster {
    public static void main(String[] args){
        for(var s:SignedPopulationSite.values()){
            if(s.newCommercialProposal()||s.hoverProposal())continue;
            if(s.pidgeyProposal()||s.rattataProposal()||s==SignedPopulationSite.MORAINE_STARLY_F027)continue;
            var cells=new LinkedHashMap<SignedPopulationSite.Feet,String>();
            addTread(cells,s.stand,s.footing(s.stand));
            for(int x=s.bed.x()-s.bedRadius();x<=s.bed.x()+s.bedRadius();x++)for(int z=s.bed.z()-s.bedRadius();z<=s.bed.z()+s.bedRadius();z++){
                var feet=new SignedPopulationSite.Feet(x,s.bed.y(),z);addTread(cells,feet,s.footing(feet));
            }
            for(var q:s.retreat())addTread(cells,q.cell(),q.material());
            for(var q:s.ray())put(cells,q,"minecraft:air");
            for(var q:new SignedPopulationSite.Block[]{s.cover(),s.secondaryCover(),s.tertiaryCover()})if(q!=null)put(cells,q.cell(),q.material());
            // F011: all 27 exact source stance columns remain open
            // to native world top, including the actual bed and observer.
            if(s.cleffaProposal()){
                var treads=new LinkedHashSet<SignedPopulationSite.Feet>();
                treads.add(s.stand);
                for(int x=s.bed.x()-1;x<=s.bed.x()+1;x++)for(int z=s.bed.z()-1;z<=s.bed.z()+1;z++)
                    treads.add(new SignedPopulationSite.Feet(x,s.bed.y(),z));
                for(var q:s.retreat())treads.add(q.cell());
                for(var q:treads)for(int y=q.y();y<=319;y++)put(cells,new SignedPopulationSite.Feet(q.x(),y,q.z()),"minecraft:air");
            }
            // Existing F078 behavior's short native refuge path, not merely
            // the managed insertion bed. Values taken from its exact route.
            if(s==SignedPopulationSite.EMBER_F078)for(var q:new SignedPopulationSite.Feet[]{
                new SignedPopulationSite.Feet(-1009,87,630),new SignedPopulationSite.Feet(-1009,87,631),
                new SignedPopulationSite.Feet(-1008,87,631),new SignedPopulationSite.Feet(-1008,87,632),new SignedPopulationSite.Feet(-1008,87,633)})
                addTread(cells,q,"minecraft:blackstone");
            System.out.printf("SITE %s %d %d %d %d %d %d%n",s.family,s.bed.x(),s.bed.y(),s.bed.z(),s.stand.x(),s.stand.y(),s.stand.z());
            for(var e:cells.entrySet())System.out.printf("CELL %d %d %d %s%n",e.getKey().x(),e.getKey().y(),e.getKey().z(),e.getValue());
        }
    }
    private static void addTread(Map<SignedPopulationSite.Feet,String> cells,SignedPopulationSite.Feet p,String floor){
        if(floor==null)throw new IllegalStateException("missing source footing");
        put(cells,new SignedPopulationSite.Feet(p.x(),p.y()-1,p.z()),floor);
        for(int dy=0;dy<3;dy++)put(cells,new SignedPopulationSite.Feet(p.x(),p.y()+dy,p.z()),"minecraft:air");
    }
    private static void put(Map<SignedPopulationSite.Feet,String> cells,SignedPopulationSite.Feet p,String value){
        var old=cells.putIfAbsent(p,value);
        if(old!=null&&!old.equals(value)&&!value.equals("*exact_previous*"))throw new IllegalStateException("contradictory source geometry "+p);
    }
}
