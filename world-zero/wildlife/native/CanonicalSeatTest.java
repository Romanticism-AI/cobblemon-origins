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
        String raw=canonical.stringPropertyNames().stream().sorted()
            .map(k->k+"="+canonical.getProperty(k)).collect(java.util.stream.Collectors.joining("\n"));
        byte[] stable=raw.getBytes(java.nio.charset.StandardCharsets.US_ASCII);
        require(FabricGuardianMod.Config.parseLate(stable,now).equals(c));
        for (String invalid:List.of(raw+"\nsite=2",raw+"\nunknown=1",raw.replace("mode=canonical_starter","mode=duo_lab"),
            raw.replace("minimumLevel=3","minimumLevel=03"),raw.replace("pokemon="+u(4),"pokemon="+u(3)))) {
            try { FabricGuardianMod.Config.parseLate(invalid.getBytes(java.nio.charset.StandardCharsets.US_ASCII),now);
                throw new AssertionError("invalid late binding accepted"); }
            catch (IllegalArgumentException expected) {}
        }
        UUID entity=c.binding().guardian(), creature=c.binding().pokemon();
        boolean[] main={false}, physicallyValid={false}, seatsValid={true};
        Instant[] current={now};
        int[] opens={0};
        var candidate=new ReceiptAuthority.ServerView() {
            public Instant now(){return current[0];}
            public boolean onServerThread(){return main[0];}
            public Optional<GuardianEvidence.Binding> active(UUID e,UUID p) {
                return now().isBefore(c.binding().expires()) && e.equals(entity) && p.equals(creature) && seatsValid[0]
                    ? Optional.of(c.binding()):Optional.empty();
            }
            public boolean guardianAtStart(GuardianEvidence.Binding b){ return physicallyValid[0] && b.equals(c.binding()); }
            public Optional<ReceiptAuthority.Seat> currentSeat(UUID id) { return Optional.empty(); }
        };
        var late=new FabricGuardianMod.LateView(()->current[0],()->main[0],i->{
            if(++opens[0]==1) throw new java.nio.file.NoSuchFileException("fixture");
            return candidate;
        });
        require(late.active(entity,creature).isEmpty() && opens[0]==0);
        main[0]=true;
        require(late.active(entity,creature).isEmpty() && opens[0]==1); // No binding yet.
        require(late.active(entity,creature).isEmpty() && opens[0]==2); // Same IDs, wrong physical room.
        physicallyValid[0]=true;
        require(late.active(entity,UUID.randomUUID()).isEmpty() && opens[0]==3);
        require(late.active(entity,creature).filter(c.binding()::equals).isPresent() && opens[0]==4);
        require(late.guardianAtStart(c.binding()));
        require(late.active(UUID.randomUUID(),creature).isEmpty() && opens[0]==4); // Can't replace a binding.
        seatsValid[0]=false;
        require(late.active(entity,creature).isEmpty() && opens[0]==4); // Revoked during encounter.
        seatsValid[0]=true;
        current[0]=c.binding().expires();
        require(late.active(entity,creature).isEmpty() && opens[0]==4); // Can't renew expired binding.
        var debrief=new FabricGuardianMod.ReturnDebrief();
        UUID own=c.first(), outsider=UUID.fromString(u(99));
        require(!debrief.ready(own,true,true)); // Geometry and hand-written tags cannot queue it.
        debrief.earned(own,false);
        require(debrief.pending()==null);
        debrief.earned(own,true);
        debrief.earned(outsider,true); // Cannot replace an existing solo return claim.
        require(!debrief.ready(outsider,true,true) && !debrief.ready(own,false,true)
            && !debrief.ready(own,true,false) && debrief.ready(own,true,true));
        debrief.completed(outsider);
        require(debrief.ready(own,true,true));
        debrief.completed(own);
        require(!debrief.ready(own,true,true));
        require(FabricGuardianMod.foot(1503.0,1503) && FabricGuardianMod.foot(1503.999,1503)
            && !FabricGuardianMod.foot(1504.0,1503) && !FabricGuardianMod.foot(Double.NaN,1503)
            && !FabricGuardianMod.foot(-1503.0,1503));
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
