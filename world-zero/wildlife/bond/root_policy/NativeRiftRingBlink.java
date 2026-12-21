package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1934;
import net.minecraft.class_1799;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RiftRingBlink.Outcome;
import static origins.partybond.root.TideSlidePolicy.*;

/** Typed, unregistered F007 gateway. No item issuer, trigger, auth or movement backend. */
final class NativeRiftRingBlink {
    private static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    record Permit(Object room, Box leash, Object issuedRing, Object activeBond, class_1799 exactOffhand) {
        boolean complete() {
            return room!=null&&leash!=null&&leash.valid()&&issuedRing!=null&&activeBond!=null&&exactOffhand!=null;
        }
        boolean same(Permit p) {
            return p!=null&&room==p.room&&leash.equals(p.leash)&&issuedRing==p.issuedRing
                &&activeBond==p.activeBond&&exactOffhand==p.exactOffhand;
        }
    }
    interface TrustedPermit {
        /** Attest against a server-owned issuance/equipment ledger and a current active Psychic
         * Bond for this exact native Pokemon; also require the current signed rehearsal room,
         * movement eligibility, and mutually exclusive legacy datapack writer being inactive.
         * ItemStack identity is just consistency evidence, never issuance proof.
         * A name, model, command tag, score or raw client ItemStack cannot create this permit.
         */
        Permit verified(MinecraftServer server,class_3218 world,class_3222 owner,int tick,UUID pokemon);
    }
    interface TrustedHost extends TrustedPermit {
        /** Confirm all permit records and the actual native position/collision again, then write
         * exactly one position on the server thread or return false without a mutation.
         * No delayed command, permission setter, iframes, or movement beyond this path.
         */
        boolean compareAndMove(MinecraftServer server,class_3218 world,class_3222 owner,int tick,UUID pokemon,
                               Permit permit,V expected,V destination);
    }
    private final MinecraftServer server;
    private final UUID account;
    private final NativeRootBondEligibility nativeRoots;
    private final RiftRingBlink state;
    private final TrustedPermit host;
    private final boolean nativeWriter;private final NativeTeleportReceipt transport;
    private NativeRiftRingBlink(MinecraftServer server,UUID account,NativeRootBondEligibility nativeRoots,
                                RiftRingBlink state,TrustedPermit host,boolean nativeWriter,NativeTeleportReceipt transport) {
        this.server=server;this.account=account;this.nativeRoots=nativeRoots;this.state=state;this.host=host;this.nativeWriter=nativeWriter;this.transport=transport;
    }
    static NativeRiftRingBlink candidateOnly(boolean enabled,MinecraftServer server,UUID account,
            Path roots,Path catalog,NativeRootBondEligibility.PrivateAdmission admission,TrustedHost host) throws IOException {
        return create(enabled,server,account,roots,catalog,admission,host,false);
    }
    /** Compile-only concrete positional writer. The same independent server-owned permit still must exist. */
    static NativeRiftRingBlink candidateNativeWriterOnly(boolean enabled,MinecraftServer server,UUID account,
            Path roots,Path catalog,NativeRootBondEligibility.PrivateAdmission admission,TrustedPermit host) throws IOException {
        return create(enabled,server,account,roots,catalog,admission,host,true);
    }
    private static NativeRiftRingBlink create(boolean enabled,MinecraftServer server,UUID account,
            Path roots,Path catalog,NativeRootBondEligibility.PrivateAdmission admission,TrustedPermit host,
            boolean nativeWriter) throws IOException {
        if(!enabled)return new NativeRiftRingBlink(null,null,null,null,null,false,null);
        if(server==null||!server.method_18854()||account==null||account.equals(new UUID(0L,0L))
            ||roots==null||catalog==null||admission==null||host==null)
            throw new IllegalArgumentException("exact F007 native scope required");
        if(!CATALOG.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed Rift Ring catalog");
        var nativeRoots=NativeRootBondEligibility.candidateOnly(true,server,roots,admission);
        var state=RiftRingBlink.candidateOnly(true,RootBondPolicy.readExact(roots),server,account);
        return new NativeRiftRingBlink(server,account,nativeRoots,state,host,nativeWriter,nativeWriter?NativeTeleportReceipt.exact():null);
    }
    private record NativeWitness(RiftRingBlink.Witness effect,Permit permit,NativeTeleportReceipt.State transport) {}
    private static Integer score(class_3218 world,class_3222 owner,String key) {
        var board=world.method_8428();
        var objective=board.method_1170(key);
        var row=objective==null?null:board.method_55430(owner,objective);
        return row==null?null:row.method_55397();
    }
    private NativeWitness witness(class_3218 world,class_3222 owner,int tick,UUID pokemon) {
        if(world==null||owner==null||!account.equals(owner.method_5667())
            ||!server.method_18854()||server.method_3780()!=tick||!owner.method_24828()
            ||owner.method_5765()||owner.method_5799()||owner.field_13974.method_14257()!=class_1934.field_9216)
            return null;
        var auth=nativeRoots.observe(world,owner,tick,pokemon);
        if(auth.decision().reason()!=Reason.BASE_ELIGIBLE||!"F007".equals(auth.decision().family())
            ||auth.role()!=PlayerClass.MAGE||auth.ownership()==null)return null;
        Integer lv=score(world,owner,"owzp_lv");
        if(lv==null||lv<2||lv>10||!Objects.equals(1,score(world,owner,"owz_realm"))
            ||!Objects.equals(1,score(world,owner,"owpa_home"))
            ||!Objects.equals(0,score(world,owner,"owz_entry_safe")))return null;
        var permit=host.verified(server,world,owner,tick,pokemon);
        if(permit==null||!permit.complete()||permit.exactOffhand()!=owner.method_6079()
            ||!permit.same(host.verified(server,world,owner,tick,pokemon))
            ||permit.exactOffhand()!=owner.method_6079())return null;
        var transportState=nativeWriter?transport.read(owner.field_13987):null;
        if(nativeWriter&&!NativeTeleportReceipt.idle(transportState))return null;
        var v=owner.method_19538();
        var b=owner.method_5829();
        var frame=new Frame(auth.ownership(),permit.room(),permit.leash(),new V(v.method_10216(),v.method_10214(),v.method_10215()),
            owner.method_36454(),new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324));
        return new NativeWitness(new RiftRingBlink.Witness(frame,auth.role(),
            new RiftRingBlink.Equipment(permit.issuedRing(),permit.activeBond(),pokemon,true,true),true,true,lv),permit,transportState);
    }
    Outcome cast(long sequence,class_3218 world,class_3222 owner,int tick,UUID pokemon) {
        if(host==null||!server.method_18854()||server.method_3780()!=tick)return Outcome.OFF;
        return state.cast(sequence,tick,pokemon,new RiftRingBlink.Attempt(){
            private NativeWitness latest;private NativeTeleportReceipt.State firstTransport;
            public RiftRingBlink.Witness current(){
                latest=witness(world,owner,tick,pokemon);
                if(latest==null)return null;
                if(nativeWriter){
                    if(firstTransport==null)firstTransport=latest.transport();
                    else if(!NativeTeleportReceipt.sameIdle(firstTransport,latest.transport()))return null;
                }
                return latest.effect();
            }
            public Ground ground(){return NativePiplupTideSlide.nativeGround(world,owner);}
            public boolean move(RiftRingBlink.Witness expected,TideSlidePolicy.Path path){
                var again=witness(world,owner,tick,pokemon);
                if(again==null||latest==null||!latest.permit().same(again.permit())
                    ||!expected.same(again.effect())||!path.equals(RiftRingBlink.forward(again.effect(),ground())))
                    return false;
                if(!nativeWriter)return ((TrustedHost)host).compareAndMove(server,world,owner,tick,pokemon,again.permit(),expected.frame().position(),path.arrival());
                // These current observations were verified on the same server thread.
                // The native API is void: a mismatch after its return is ambiguous,
                // not a no-write refusal. The outer policy disables this lease.
                var prior=transport.read(owner.field_13987);
                if(!NativeTeleportReceipt.sameIdle(firstTransport,again.transport())||!NativeTeleportReceipt.sameIdle(firstTransport,prior))return false;
                var arrival=path.arrival();
                owner.method_5859(arrival.x(),arrival.y(),arrival.z());
                var observed=owner.method_19538();
                if(owner.method_37908()!=world || !Double.isFinite(observed.method_10216())
                    ||!Double.isFinite(observed.method_10214())||!Double.isFinite(observed.method_10215())
                    ||Math.abs(observed.method_10216()-arrival.x())>1e-8
                    ||Math.abs(observed.method_10214()-arrival.y())>1e-8||Math.abs(observed.method_10215()-arrival.z())>1e-8
                    ||!NativeTeleportReceipt.issued(prior,transport.read(owner.field_13987),arrival))
                    throw new IllegalStateException("native Blink position readback differs");
                return true;
            }
        });
    }
    void revoke(){if(state!=null)state.revoke();}
}
