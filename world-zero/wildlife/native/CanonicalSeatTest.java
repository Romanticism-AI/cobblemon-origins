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
        boolean[] main={false}, physicallyValid={false}, seatsValid={true}, authenticated={false};
        Object nativeEntity=new Object(), nativeWorld=new Object();
        var start=new GuardianEvidence.NativeStart(entity,creature,nativeEntity,nativeWorld,c.binding().enrolled());
        Instant[] current={now};
        int[] opens={0};
        var candidate=new ReceiptAuthority.ServerView() {
            public Instant now(){return current[0];}
            public boolean onServerThread(){return main[0];}
            public Optional<GuardianEvidence.Binding> active(UUID e,UUID p) {
                return now().isBefore(c.binding().expires()) && e.equals(entity) && p.equals(creature) && seatsValid[0]
                    ? Optional.of(c.binding()):Optional.empty();
            }
            public boolean matchStart(GuardianEvidence.Binding b,GuardianEvidence.NativeStart trial){
                return physicallyValid[0] && b.equals(c.binding()) && trial.matches(nativeEntity,nativeWorld);
            }
            public Optional<ReceiptAuthority.Seat> currentSeat(UUID id) { return Optional.empty(); }
        };
        var late=new FabricGuardianMod.LateView(()->current[0],()->main[0],i->{
            if(++opens[0]==1) throw new java.nio.file.NoSuchFileException("fixture");
            return candidate;
        });
        var authority=ReceiptAuthority.privateCanonicalClear(late,(payload,mac)->true,new byte[32],
            id -> authenticated[0],(binding,owner) -> {});
        require(authority.lookupAtStart(start).isEmpty() && opens[0]==0);
        main[0]=true;
        require(authority.lookup(entity,creature).isEmpty() && opens[0]==0); // No IO before native start.
        require(authority.lookupAtStart(start).isEmpty() && opens[0]==1); // File not present.
        require(authority.lookupAtStart(start).isEmpty() && opens[0]==2); // Wrong physical room.
        physicallyValid[0]=true;
        require(authority.lookupAtStart(start).isEmpty() && opens[0]==3); // Auth refused; not frozen.
        authenticated[0]=true;
        var extra=new java.util.HashSet<>(c.binding().enrolled());
        extra.add(UUID.randomUUID());
        require(authority.lookupAtStart(new GuardianEvidence.NativeStart(entity,creature,nativeEntity,nativeWorld,extra))
            .isEmpty() && opens[0]==4); // Wrong actor list cannot freeze the authority.
        require(authority.lookupAtStart(new GuardianEvidence.NativeStart(entity,creature,new Object(),nativeWorld,c.binding().enrolled()))
            .isEmpty() && opens[0]==5); // Same UUID, replaced native object.
        require(authority.lookupAtStart(new GuardianEvidence.NativeStart(entity,creature,nativeEntity,new Object(),c.binding().enrolled()))
            .isEmpty() && opens[0]==6); // Same-named world, not the same native world.
        require(authority.lookup(entity,creature).isEmpty() && opens[0]==6);
        require(authority.lookupAtStart(start).filter(c.binding()::equals).isPresent() && opens[0]==7);
        require(authority.lookup(entity,creature).filter(c.binding()::equals).isPresent() && opens[0]==7);
        require(authority.lookup(UUID.randomUUID(),creature).isEmpty() && opens[0]==7);
        seatsValid[0]=false;
        require(authority.lookup(entity,creature).isEmpty() && opens[0]==7); // Revoked seat.
        seatsValid[0]=true;
        current[0]=c.binding().expires();
        require(authority.lookup(entity,creature).isEmpty() && opens[0]==7); // Cannot extend exact lease.
        var debrief=new FabricGuardianMod.ReturnDebrief();
        UUID own=c.first();
        Object player=new Object(),listener=new Object(),channel=new Object(),world=new Object();
        var seat=new FabricGuardianMod.ReturnSeat(own,player,listener,channel,world,22,27,0,150);
        require(!debrief.ready(seat,now,100,true,true,22));
        debrief.earned(c.binding(),seat,true,true,now); // Previous ordinary survey cannot turn into native return.
        require(debrief.pending()==null);
        debrief.earned(c.binding(),seat,false,false,now);
        require(debrief.pending()==null);
        debrief.earned(c.binding(),seat,true,false,now);
        var marker=Objects.requireNonNull(debrief.pending());
        debrief.earned(c.binding(),seat,true,false,now); // Cannot replace original claim.
        require(marker==debrief.pending());
        require(!debrief.ready(seat,now,100,false,true,22)); // Falling / gliding.
        require(!debrief.ready(seat,now,100,true,false,22)); // Replaced or unloaded floor.
        require(!debrief.ready(seat,now,100,true,true,23)); // Wrong native return stamp.
        require(!debrief.ready(seat,now,150,true,true,22)); // Exact scoreboard expiry.
        require(!debrief.ready(seat,c.binding().expires(),100,true,true,22)); // Exact owner wall-time expiry.
        for(var changed:List.of(new FabricGuardianMod.ReturnSeat(own,new Object(),listener,channel,world,22,27,0,150),
                new FabricGuardianMod.ReturnSeat(own,player,listener,new Object(),world,22,27,0,150),
                new FabricGuardianMod.ReturnSeat(own,player,listener,channel,world,23,27,0,150),
                new FabricGuardianMod.ReturnSeat(own,player,listener,channel,world,22,28,0,150),
                new FabricGuardianMod.ReturnSeat(own,player,listener,channel,world,22,27,1,150))) {
            require(!debrief.ready(changed,now,100,true,true,22));
        }
        require(debrief.ready(seat,now,100,true,true,22));
        debrief.completed(marker);
        require(!debrief.ready(seat,now,100,true,true,22));
        require(FabricGuardianMod.foot(1503.0,1503) && FabricGuardianMod.foot(1503.999,1503)
            && !FabricGuardianMod.foot(1504.0,1503) && !FabricGuardianMod.foot(Double.NaN,1503)
            && !FabricGuardianMod.foot(-1503.0,1503));
        require(FabricGuardianMod.height(69.0,69) && !FabricGuardianMod.height(69.4,69)
            && !FabricGuardianMod.height(Double.NaN,69));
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
