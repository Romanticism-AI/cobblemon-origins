package origins.partybond.root;

import java.util.List;
import net.minecraft.class_1282;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateMitigationArbiter.*;

/** OFF native single-frame coordinator. No Mixin registration, input issuer, authenticated admission provider or static mount. */
final class PrivateNativeMitigationCoordinator {
    enum Phase{HEAD,OPERAND,NORMAL_RETURN}
    interface Authority{
        /** Independently admitted exact authenticated connection/life/profile/room and original stock damage action;
         * all currently approved mutually exclusive candidates, same opaque witnesses at every phase. */
        Frame current(MinecraftServer s,class_3218 w,class_3222 actor,class_1282 source,int tick,Phase phase);
    }
    private interface NativeOffer{float call(class_1282 source,float stock,int tick);}
    private interface NativeReturn{void call(class_1282 source,int tick);}
    private interface NativeCheckedReturn{boolean call(class_1282 source,int tick);}
    private interface Binding{boolean current(MinecraftServer s,class_3218 w,class_3222 actor);}
    private static final class BoundWriter implements Writer{
        private final Root root;private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
        private final Binding binding;private final NativeOffer offer;private final NativeReturn normalReturn;private final Runnable retirement;
        BoundWriter(Root root,MinecraftServer s,class_3218 w,class_3222 a,Binding b,NativeOffer o,NativeReturn n,Runnable r){
            this.root=root;server=s;world=w;actor=a;binding=b;offer=o;normalReturn=n;retirement=r;
        }
        boolean bound(MinecraftServer s,class_3218 w,class_3222 a){return s==server&&w==world&&a==actor&&binding.current(s,w,a);}
        public Root root(){return root;}
        public float before(Object source,float stock,int tick){
            if(!(source instanceof class_1282 damage)||!bound(server,world,actor))throw new IllegalStateException("unbound private writer");
            return offer.call(damage,stock,tick);
        }
        public void after(Object source,int tick){
            if(!(source instanceof class_1282 damage)||!bound(server,world,actor))throw new IllegalStateException("unbound private writer");
            normalReturn.call(damage,tick);
        }
        public void revoke(){retirement.run();}
    }
    private static Writer bind(Root root,MinecraftServer s,class_3218 w,class_3222 a,Binding binding,NativeOffer offer,NativeReturn finish,Runnable retire){
        if(s==null||w==null||a==null||!s.method_18854()||!binding.current(s,w,a))throw new IllegalArgumentException("writer bound to different actor");
        return new BoundWriter(root,s,w,a,binding,offer,finish,retire);
    }
    private static Writer checked(Root root,MinecraftServer s,class_3218 w,class_3222 a,Binding b,NativeOffer offer,NativeCheckedReturn finish,Runnable retire){
        final boolean[] changed={false};
        return bind(root,s,w,a,b,(source,stock,t)->{changed[0]=false;float out=offer.call(source,stock,t);changed[0]=out<stock;return out;},
            (source,t)->{boolean expected=changed[0];changed[0]=false;if(!finish.call(source,t)&&expected)throw new IllegalStateException("unsettled southern mitigation");},retire);
    }
    static Writer larvitarBrace(MinecraftServer s,class_3218 w,class_3222 a,NativeLarvitarBraceDebit c){
        if(c==null)throw new IllegalArgumentException("missing Dirt Brace");
        return checked(Root.F076_DIRT_BRACE,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer southernSupportWard(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernSupportWardDebit c){
        if(c==null)throw new IllegalArgumentException("missing shared Southern Support Ward");
        return checked(Root.SOUTH_SUPPORT_WARD,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer vulpixFlash(MinecraftServer s,class_3218 w,class_3222 a,NativeVulpixFireDebit c){
        if(c==null)throw new IllegalArgumentException("missing Flash Fire");
        return checked(Root.F086_FLASH_FIRE,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer poliwagWater(MinecraftServer s,class_3218 w,class_3222 a,NativePoliwagWaterAbsorb c){
        if(c==null)throw new IllegalArgumentException("missing Water Absorb");
        return checked(Root.F088_WATER_ABSORB,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer correctedThreadGuard(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedSewaddleDebit c){if(c==null)throw new IllegalArgumentException("missing selected F055 exclusive guard debit");return checked(Root.F055_CORRECTED_THREAD_GUARD,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);}
    static Writer correctedAron(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedAronIronBrace c){if(c==null)throw new IllegalArgumentException("missing selected F033 Iron Brace");return checked(Root.F033_CORRECTED_ARON,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::revoke);}
    static Writer correctedDuskull(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedDuskullGaze c){if(c==null)throw new IllegalArgumentException("missing selected Duskull exclusive mitigation");return checked(Root.F041_CORRECTED_DUSKULL,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::revoke);}
    static Writer correctedGuardian(MinecraftServer s,class_3218 w,class_3222 a,NativeStage33GuardianDebit c){if(c==null)throw new IllegalArgumentException("missing corrected Guardian class mitigation");return checked(Root.STAGE33_CORRECTED_GUARDIAN,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);}
    static Writer grainCircleDot(MinecraftServer s,class_3218 w,class_3222 a,NativeGrainDotDebit c){if(c==null)throw new IllegalArgumentException("missing Grain Circle exact DoT");return checked(Root.F077_GRAIN_DOT,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);}
    static Writer torchicHearth(MinecraftServer s,class_3218 w,class_3222 a,NativeTorchicHearthDebit c){if(c==null)throw new IllegalArgumentException("missing Hearth Stance native debit");return checked(Root.F084_HEARTH_STANCE,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);}
    static Writer southernBasicWeaken(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernWeakenDebit c){
        if(c==null)throw new IllegalArgumentException("missing exact ordinary basic weakness");return checked(Root.SOUTH_BASIC_WEAKEN,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer classGuard(MinecraftServer s,class_3218 w,class_3222 a,NativeStage33ClassGuardDebit c){
        if(c==null)throw new IllegalArgumentException("missing exact class talent Guard");
        return checked(Root.STAGE33_CLASS_GUARD,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer litwickFlash(MinecraftServer s,class_3218 w,class_3222 a,NativeLitwickFlashDebit c){if(c==null)throw new IllegalArgumentException("missing exact Litwick Flash Fire");return checked(Root.F014_FLASH_FIRE,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);}
    static Writer shellGuard(MinecraftServer s,class_3218 w,class_3222 a,NativeOshawottShellDuel c){
        if(c==null)throw new IllegalArgumentException("missing Shell Guard controller");
        return bind(Root.F016_SHELL_GUARD,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::revoke);
    }
    static Writer raltsWard(MinecraftServer s,class_3218 w,class_3222 a,NativeRaltsWardDebit c){
        if(c==null)throw new IllegalArgumentException("missing Ralts Ward controller");
        return bind(Root.F018_RALTS_WARD,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    static Writer braveStance(MinecraftServer s,class_3218 w,class_3222 a,NativeRuffletBraveStance c){
        if(c==null)throw new IllegalArgumentException("missing Brave Stance controller");
        return bind(Root.F019_BRAVE_STANCE,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::revoke);
    }
    static Writer snowHollow(MinecraftServer s,class_3218 w,class_3222 a,NativeSnoruntSnowHollow c){
        if(c==null)throw new IllegalArgumentException("missing Snow Hollow controller");
        return bind(Root.F024_SNOW_HOLLOW,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::revoke);
    }
    static Writer aronBrace(MinecraftServer s,class_3218 w,class_3222 a,NativeAronIronBrace c){
        if(c==null)throw new IllegalArgumentException("missing Iron Brace controller");
        return bind(Root.F033_IRON_BRACE,s,w,a,c::boundTo,c::beforeNativeAbsorption,c::afterNativeDamage,c::abandon);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final Authority authority;private final PrivateMitigationArbiter arbiter;
    private boolean busy,headOpen,retired;
    private PrivateNativeMitigationCoordinator(MinecraftServer s,class_3218 w,class_3222 a,Authority h){
        server=s;world=w;actor=a;authority=h;arbiter=new PrivateMitigationArbiter(s!=null);
    }
    static PrivateNativeMitigationCoordinator candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 a,Authority authority){
        if(!enabled)return new PrivateNativeMitigationCoordinator(null,null,null,null);
        if(s==null||w==null||a==null||authority==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)
            throw new IllegalArgumentException("exact private native coordinator scope");
        return new PrivateNativeMitigationCoordinator(s,w,a,authority);
    }
    private boolean live(int t){
        return server!=null&&!retired&&server.method_18854()&&server.method_3780()==t&&server.method_3860()&&server.method_3828()&&server.method_43500()
            &&!server.method_3724()&&actor.method_37908()==world&&!actor.method_31481()&&actor.method_5805()
            &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;
    }
    private Frame frame(class_1282 source,int t,Phase phase){
        if(!live(t)||source==null)return null;
        var f=authority.current(server,world,actor,source,t,phase);
        if(f==null||!f.valid()||f.server()!=server||f.world()!=world||f.actor()!=actor||f.source()!=source||f.tick()!=t)return null;
        // No arbitrary Writer implementation or cross-player root adapter can acquire this concrete native seam.
        for(Writer candidate:f.claims())if(!(candidate instanceof BoundWriter b)||!b.bound(server,world,actor))return null;
        return live(t)?f:null;
    }
    Entry head(class_1282 source,int t){
        if(!live(t))return Entry.OFF;
        if(busy||headOpen){close();return Entry.OFF;}
        busy=true;
        try{
            var result=arbiter.head(frame(source,t,Phase.HEAD));
            headOpen=result==Entry.SELECTED||result==Entry.STOCK||result==Entry.CONFLICT;
            return result;
        }catch(RuntimeException|LinkageError unknown){close();return Entry.OFF;}
        finally{busy=false;}
    }
    float postArmor(class_1282 source,float stock,int t){
        if(server==null||!server.method_18854())return stock;
        if(busy){close();return stock;}
        if(!headOpen)return stock;
        busy=true;
        try{
            var f=frame(source,t,Phase.OPERAND);
            float out=arbiter.operand(f,stock);
            if(arbiter.closed()){close();return stock;}
            return out;
        }catch(RuntimeException|LinkageError unknown){close();return stock;}
        finally{busy=false;}
    }
    /** Only an original normal stock return. Boolean confirms pairing, not effect or actual combat success. */
    boolean finish(class_1282 source,int t){
        if(server==null||!server.method_18854())return false;
        if(busy){close();return false;}
        if(!headOpen)return false;
        busy=true;
        try{
            boolean paired=arbiter.finish(frame(source,t,Phase.NORMAL_RETURN));
            if(!paired||arbiter.closed())close();return paired;
        }catch(RuntimeException|LinkageError unknown){close();return false;}
        finally{headOpen=false;busy=false;}
    }
    void close(){if(server!=null&&server.method_18854()){retired=true;headOpen=false;arbiter.close();}}
}
