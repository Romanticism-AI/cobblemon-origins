package origins.gustbreak;

import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import static origins.gustbreak.GustbreakPopulation.Habitat.*;

final class GustbreakPopulationTest {
    static final Object WORLD=new Object(), SESSION=new Object();
    static final UUID PLAYER=new UUID(1,1), RATTATA=new UUID(1,2), GEODUDE=new UUID(1,3), MON=new UUID(1,4);
    static final long START=1L<<34;
    static final class Fixture implements GustbreakPopulation.Host {
        long now=START;
        boolean authorized=true,loaded=true,floor=true,clear=true,vacant=true,qualified=true;
        int realm=2,level=6,reads;
        double distance=6;
        GustbreakPopulation.Original specimen;
        GustbreakPopulation.Terminal terminal;
        @Override public boolean authorizedServerThread(Object w,String region) {
            return authorized&&WORLD==w&&GustbreakPopulation.REGION.equals(region);
        }
        @Override public GustbreakPopulation.Bed inspect(Object w,GustbreakPopulation.Habitat h) {
            reads++;
            return new GustbreakPopulation.Bed(now,loaded,floor,clear,vacant,
                    new GustbreakPopulation.Demand(PLAYER,SESSION,realm,level,qualified,true,false,distance));
        }
        @Override public GustbreakPopulation.Original verifyInsertion(Object w,GustbreakPopulation.Habitat h,
                GustbreakPopulation.Ticket t,UUID e) {return specimen;}
        @Override public GustbreakPopulation.Terminal verifyTerminal(Object w,GustbreakPopulation.Habitat h,
                UUID entity,UUID pokemon) {return terminal;}
    }
    private static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);}
    private static GustbreakPopulation.Original original(UUID e,UUID p,GustbreakPopulation.Habitat h,boolean wild){
        return new GustbreakPopulation.Original(e,p,h.species,h.level,true,true,wild,wild,true,true);
    }
    public static void main(String[] args) throws InterruptedException {
        var f=new Fixture();
        var p=GustbreakPopulation.transientUnitTest(true,WORLD,f);
        check(GustbreakPopulation.transientUnitTest(false,WORLD,f).seek(MOSS_LEE)==null&&f.reads==0,"default off");
        f.authorized=false;check(p.seek(MOSS_LEE)==null&&f.reads==0,"no authority");f.authorized=true;
        var raced=new AtomicReference<GustbreakPopulation.Ticket>();
        var t=new Thread(()->raced.set(p.seek(MOSS_LEE)));
        t.start();t.join();
        check(raced.get()==null&&f.reads==0,"not on construction thread");
        f.loaded=false;check(p.seek(MOSS_LEE)==null,"unloaded");f.loaded=true;
        f.floor=false;check(p.seek(MOSS_LEE)==null,"changed pad");f.floor=true;
        f.clear=false;check(p.seek(MOSS_LEE)==null,"occupied landing");f.clear=true;
        f.vacant=false;check(p.seek(MOSS_LEE)==null,"pre-existing specimen");f.vacant=true;
        f.qualified=false;check(p.seek(MOSS_LEE)==null,"no current profile");f.qualified=true;
        f.realm=1;check(p.seek(MOSS_LEE)==null,"cross-realm");f.realm=2;
        f.level=5;check(p.seek(MOSS_LEE)==null,"underlevel");f.level=6;
        f.distance=Double.NaN;check(p.seek(MOSS_LEE)==null,"invalid distance");
        f.distance=3;check(p.seek(MOSS_LEE)==null,"inside landing perimeter");f.distance=6;
        var a=p.seek(MOSS_LEE);
        check(a!=null&&p.seek(MOSS_LEE)==null,"one outstanding reservation");
        var b=p.seek(BASALT_SHOULDER);
        check(b!=null&&b!=a,"independent habitat");
        f.specimen=original(RATTATA,MON,MOSS_LEE,false);
        check(!p.bind(a,RATTATA),"native owned rejection");
        f.specimen=original(RATTATA,MON,BASALT_SHOULDER,true);
        check(!p.bind(a,RATTATA),"wrong species/level");
        f.specimen=original(RATTATA,MON,MOSS_LEE,true);
        check(p.bind(a,RATTATA)&&!p.bind(a,RATTATA),"exact bind once");
        f.specimen=original(GEODUDE,MON,BASALT_SHOULDER,true);
        check(!p.bind(b,GEODUDE),"native pokemon UUID cannot occupy both beds");
        f.specimen=original(GEODUDE,new UUID(1,5),BASALT_SHOULDER,true);
        check(p.bind(b,GEODUDE),"second distinct original");
        f.now+=17;
        check(!p.retire(MOSS_LEE)&&p.seek(MOSS_LEE)==null,"vacancy/unload alone cannot repopulate");
        f.terminal=GustbreakPopulation.Terminal.CAUGHT_NOW_OWNED;
        f.loaded=false;check(!p.retire(MOSS_LEE),"terminal processing fails closed on unloaded territory");
        f.loaded=true;check(p.retire(MOSS_LEE)&&!p.retire(MOSS_LEE),"capture retirement only once");
        f.now-=1;check(p.seek(MOSS_LEE)==null,"clock regression");
        f.now=START+17+599;check(p.seek(MOSS_LEE)==null,"cooldown fence");
        f.now++;
        var c=p.seek(MOSS_LEE);
        check(c!=null&&c!=a&&!p.bind(a,RATTATA),"exact boundary admits fresh reservation only");
        f.specimen=original(RATTATA,MON,MOSS_LEE,true);
        check(!p.bind(c,RATTATA),"retired native identity cannot be rebound");
        var replacement=new UUID(1,6);
        f.specimen=original(replacement,new UUID(1,7),MOSS_LEE,true);
        check(p.bind(c,replacement),"fresh replacement accepted in the same true tick");
        f.terminal=GustbreakPopulation.Terminal.REMOVED_OR_DEAD;
        check(p.retire(MOSS_LEE),"replacement can retire and begin second cycle");
        f.now+=600;
        var uncertain=p.seek(MOSS_LEE);
        check(uncertain!=null,"second cooldown completed");
        f.now++;
        check(!p.bind(uncertain,RATTATA)&&p.seek(MOSS_LEE)==null,"ambiguous insert stays quarantined after tick");
        check(p.seek(BASALT_SHOULDER)==null,"other site retains original");
        System.out.println("Gustbreak population: 31 assertions passed; policy only, unregistered");
    }
}
