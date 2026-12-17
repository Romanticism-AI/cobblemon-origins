package origins.nativeproof;
import java.time.Instant;
import java.util.*;
final class CanonicalSeatTest {
    static void require(boolean p){ if(!p) throw new AssertionError(); }
    static String u(int n){return new UUID(0,n).toString();}
    static String key(String holder,String objective){return (holder==null?"@s":holder)+"/"+objective;}
    public static void main(String[] args) throws Exception {
        Instant now=Instant.ofEpochSecond(1000);
        Properties canonical=new Properties();
        for(var e:Map.ofEntries(Map.entry("format","origins-guardian-private-v1"),Map.entry("mode","canonical_starter"),
          Map.entry("run","5".repeat(32)),Map.entry("world","minecraft:overworld"),Map.entry("firstPlayer",u(1)),
          Map.entry("expiresAt","1100"),Map.entry("entity",u(3)),Map.entry("pokemon",u(4)),Map.entry("ticket","21"),
          Map.entry("group","8"),Map.entry("realm","2"),Map.entry("site","2"),Map.entry("minimumLevel","3"),
          Map.entry("minX","1493"),Map.entry("minY","68"),Map.entry("minZ","670"),Map.entry("maxX","1505"),
          Map.entry("maxY","73"),Map.entry("maxZ","678")).entrySet()) canonical.setProperty(e.getKey(), e.getValue());
        var c=FabricGuardianMod.Config.parse(canonical,now);
        require(c.mode()==FabricGuardianMod.SeatMode.CANONICAL_STARTER&&c.binding().enrolled().size()==1);
        require(c.contains(1499,69,673)&&!c.contains(1509,69,672)); // Guardian/staging controls distinct.
        var m=Map.ofEntries(Map.entry("#now/ocs_clock",200),Map.entry("#armed/ocs_ctl",1),
          Map.entry("#armed/owca_gate",1),Map.entry("#armed/owpa_gate",1),
          Map.entry("@s/owpa_home",2),Map.entry("@s/owpa_slot1",1),Map.entry("@s/owzp_class",5),
          Map.entry("@s/owzp_lv",3),Map.entry("@s/owca_death",0),Map.entry("#geometry/ocs_ctl",1),Map.entry("#room_reedglass/ocs_ctl",1),Map.entry("#r21/ocs_live",1),
          Map.entry("@s/ocs_exp",201),Map.entry("@s/ocs_level",3),Map.entry("@s/ocs_stage",4),
          Map.entry("@s/ocs_nonce",21),Map.entry("@s/ocs_seen",21),Map.entry("@s/ocs_group",8),Map.entry("@s/ocs_bg",8),
          Map.entry("@s/ocs_size",1),Map.entry("@s/ocs_bz",1),Map.entry("@s/ocs_role",1),Map.entry("@s/ocs_br",1),
          Map.entry("@s/ocs_site",2),Map.entry("@s/ocs_bs",2),Map.entry("@s/ocs_deaths",1),Map.entry("@s/ocs_dm",1));
        require(FabricGuardianMod.eligibleScores(c,1,(h,o)->m.get(key(h,o))));
        require(!FabricGuardianMod.eligibleScores(c,2,(h,o)->m.get(key(h,o))));
        for(var item:m.entrySet()){
            require(!FabricGuardianMod.eligibleScores(c,1,(h,o) -> key(h,o).equals(item.getKey()) ? -1 : m.get(key(h,o))));
        }
        require(!FabricGuardianMod.eligibleScores(c,1,(h,o)->key(h,o).equals("@s/ocs_exp")?200:m.get(key(h,o))));
        require(!FabricGuardianMod.eligibleScores(c,1,(h,o)->key(h,o).equals("@s/owzp_lv")?2:m.get(key(h,o))));
        require(!FabricGuardianMod.eligibleScores(c,1,(h,o)->key(h,o).equals("@s/owpa_home")?1:m.get(key(h,o))));
        require(!FabricGuardianMod.eligibleScores(c,1,(h,o)->key(h,o).equals("@s/owca_death")?1:m.get(key(h,o))));
        record Pos(int x,int y,int z) {}
        var physical=new HashMap<Pos,String>();
        for (var pad:FabricGuardianMod.REEDGLASS) {
            physical.put(new Pos(pad.x(),pad.y()-1,pad.z()),pad.floor());
            physical.put(new Pos(pad.x(),pad.y(),pad.z()),"minecraft:air");
            physical.put(new Pos(pad.x(),pad.y()+1,pad.z()),"minecraft:air");
        }
        require(FabricGuardianMod.exactWitnesses((x,y,z)->physical.get(new Pos(x,y,z))));
        for (var point:physical.keySet()) {
            require(!FabricGuardianMod.exactWitnesses((x,y,z)->point.equals(new Pos(x,y,z)) ? null : physical.get(new Pos(x,y,z))));
            require(!FabricGuardianMod.exactWitnesses((x,y,z)->point.equals(new Pos(x,y,z)) ? "minecraft:water" : physical.get(new Pos(x,y,z))));
        }
        canonical.setProperty("secondPlayer",u(2));
        try { FabricGuardianMod.Config.parse(canonical,now); throw new AssertionError("no native canonical duo");}
        catch(IllegalArgumentException expected) { }
        canonical.remove("secondPlayer");
        canonical.setProperty("minX","1497"); canonical.setProperty("maxX","1499");
        try { FabricGuardianMod.Config.parse(canonical,now); throw new AssertionError("off room"); }
        catch(IllegalArgumentException expected) { }
        if (args.length==2) {
            var proof=java.nio.file.Path.of(args[0]);var job=java.nio.file.Path.of(args[1]);
            FabricGuardianMod.verifyRoomProof(proof,job);
            try { FabricGuardianMod.verifyRoomProof(job,proof); throw new AssertionError("mismatched hash"); }
            catch(java.io.IOException expected) { }
        }
        System.out.println("Canonical one-seat scope checked "+m.size()+" separate negative score cases.");
    }
}
