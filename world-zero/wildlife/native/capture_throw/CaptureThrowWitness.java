package origins.nativeproof.capturethrow;

import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.api.reactive.Observable;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import com.cobblemon.mod.common.item.PokeBallItem;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.minecraft.class_1268;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3225;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Observes exact accepted throw and native debit. No public arm, callbacks, item writer or capture authority. */
public final class CaptureThrowWitness implements AutoCloseable {
    private static final AtomicReference<CaptureThrowWitness> ACTIVE=new AtomicReference<>();
    private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    private static final String USE="(Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1271;";
    private static final String MANAGER="(Lnet/minecraft/class_3222;Lnet/minecraft/class_1937;Lnet/minecraft/class_1799;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1269;";
    private static final String PACKET="(Lnet/minecraft/class_2886;)V";
    private static long generation;
    private static boolean preparing;
    record Frame(Class<?> type,String name,String descriptor,int bci){}
    record Scope(UUID deployment,UUID retainedWorld,UUID reservation,UUID account,Object independentApproval,
                 class_7822 session,long serial,int until){
        boolean same(Scope x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)
                &&reservation.equals(x.reservation)&&account.equals(x.account)&&independentApproval==x.independentApproval
                &&session==x.session&&serial==x.serial&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Exact reviewed capture reservation and independently authenticated ordinary session. No current implementation. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 actor,int tick);
    }
    private record Launch(EmptyPokeBallEntity ball,class_1799 stack,class_1268 hand,int count,int tick){}
    static final class DebitedThrow {
        private final UUID reservation,ball,account;
        private final EmptyPokeBallEntity nativeBall;
        private final class_3222 player;
        private final int tick;
        private DebitedThrow(Scope scope,Launch launch,class_3222 actor){
            reservation=scope.reservation();ball=launch.ball().method_5667();account=scope.account();
            nativeBall=launch.ball();player=actor;tick=launch.tick();
        }
        UUID reservation(){return reservation;} UUID ball(){return ball;} UUID account(){return account;} int tick(){return tick;}
        boolean matches(UUID attempt,class_3222 actor,EmptyPokeBallEntity projectile){
            return reservation.equals(attempt)&&player==actor&&nativeBall==projectile&&account.equals(actor.method_5667())
                &&ball.equals(projectile.method_5667());
        }
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final class_3244 listener;
    private final Field transportField;
    private final class_2535 transport;
    private final Scope entered;
    private final PrivateHost host;
    private volatile boolean closed;
    private boolean reading,spent;
    private Launch staged;
    private DebitedThrow accepted;
    private CaptureThrowWitness(MinecraftServer s,class_3218 w,class_3222 a,Field f,class_2535 c,Scope l,PrivateHost h){
        server=s;world=w;actor=a;listener=a.field_13987;transportField=f;transport=c;entered=l;host=h;
    }
    static synchronized CaptureThrowWitness arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PrivateHost h){
        if(!requested||s==null||w==null||a==null||h==null||!s.method_18854()||!s.method_3860()
            ||!privateRuntime(s,w)||a.field_13987==null||ACTIVE.get()!=null||preparing)return null;
        preparing=true;
        try{
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            int now=s.method_3780();
            var l=h.current(s,w,a,now);
            if(!valid(l,a,now)||l.serial()<=generation)return null;
            var witness=new CaptureThrowWitness(s,w,a,f,c,l,h);
            if(!witness.current(now)||!ACTIVE.compareAndSet(null,witness))return null;
            generation=l.serial();
            return witness;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    static boolean ordinaryPath(List<Frame> f){
        for(int i=0;i<f.size();i++)if(f.get(i).type()==PokeBallItem.class&&f.get(i).name().equals("method_7836")){
            return f.get(i).descriptor().equals(USE)&&i+3<f.size()
                &&f.get(i+1).equals(new Frame(class_1799.class,"method_7913",USE,7))
                &&f.get(i+2).equals(new Frame(class_3225.class,"method_14256",MANAGER,49))
                &&f.get(i+3).equals(new Frame(class_3244.class,"method_12065",PACKET,141));
        }
        return false;
    }
    static boolean capturePath(List<Frame> frames){
        for(int i=0;i<frames.size();i++)if(frames.get(i).type()==Observable.class
                &&frames.get(i).name().equals("subscribe$lambda$0")){
            return i+3<frames.size()&&frames.get(i).equals(new Frame(Observable.class,"subscribe$lambda$0",
                    "(Ljava/util/function/Consumer;Ljava/lang/Object;)Lkotlin/Unit;",2))
                &&frames.get(i+1).equals(new Frame(ObservableSubscription.class,"handle","(Ljava/lang/Object;)V",5))
                &&frames.get(i+2).equals(new Frame(SimpleObservable.class,"emit","([Ljava/lang/Object;)V",112))
                &&frames.get(i+3).equals(new Frame(EmptyPokeBallEntity.class,"shakeBall$lambda$0",
                    "(Lcom/cobblemon/mod/common/entity/pokemon/PokemonEntity;Lcom/cobblemon/mod/common/entity/pokeball/EmptyPokeBallEntity;Lnet/minecraft/class_3222;)Lkotlin/Unit;",263));
        }
        return false;
    }
    /** Consuming bridge only for the genuine native captured signal after proven owner storage. */
    public static boolean consumeForNativeInspection(UUID reservation,Object actor,Object projectile){
        var self=ACTIVE.get();
        return self!=null&&actor instanceof class_3222 a&&projectile instanceof EmptyPokeBallEntity b
            &&WALK.walk(s->capturePath(s.limit(15).map(f->new Frame(f.getDeclaringClass(),f.getMethodName(),
                f.getDescriptor(),f.getByteCodeIndex())).toList()))
            &&self.take(reservation,a,b)!=null;
    }
    private static boolean ordinary(){
        return WALK.walk(s->ordinaryPath(s.limit(16).map(f->new Frame(f.getDeclaringClass(),f.getMethodName(),
            f.getDescriptor(),f.getByteCodeIndex())).toList()));
    }
    private static boolean id(UUID id){return id!=null&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0);}
    private static boolean valid(Scope x,class_3222 a,int now){
        return x!=null&&id(x.deployment())&&id(x.retainedWorld())&&id(x.reservation())&&id(x.account())
            &&x.account().equals(a.method_5667())&&x.independentApproval()!=null&&x.session()!=null
            &&x.session()==a.method_45163()&&!x.session().method_51466()&&id(x.session().comp_1085())
            &&x.serial()>0&&now>=0&&x.until()>now&&x.until()-(long)now<=240;
    }
    private static boolean privateRuntime(MinecraftServer s,class_3218 w){
        if(!(s instanceof class_3176 d)||!s.method_18854()||!s.method_3860()||!s.method_3828()
            ||s.method_3724()||!s.method_43500()||w.method_8503()!=s||s.method_30002()!=w
            ||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    private boolean nativeBinding(int now)throws ReflectiveOperationException{
        var peer=transport==null?null:transport.method_10755();
        var profile=actor.method_7334();
        return !closed&&privateRuntime(server,world)&&server.method_3780()==now&&actor.method_37908()==world
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress()
            &&profile!=null&&actor.method_5667().equals(profile.getId())&&server.method_3760().method_14587(profile)
            &&!server.method_3760().method_14569(profile)
            &&actor.field_13987==listener&&listener.method_32311()==actor&&transport!=null&&transportField.get(listener)==transport
            &&transport.method_10758()&&transport.method_10771()&&!transport.method_10756()&&actor.method_5805()
            &&!actor.method_31481()&&actor.field_13974.method_14257()==class_1934.field_9216
            &&server.method_3760().method_14602(actor.method_5667())==actor&&valid(entered,actor,now);
    }
    private boolean current(int now)throws ReflectiveOperationException{
        if(closed||reading)return false;
        reading=true;
        try{return nativeBinding(now)&&entered.same(host.current(server,world,actor,now))&&nativeBinding(now);}
        finally{reading=false;}
    }
    /** Mixin-only side channel. There is no functional game change if evidence checks fail. */
    public static void launched(boolean inserted,class_1937 w,class_3222 a,EmptyPokeBallEntity projectile){
        var self=ACTIVE.get();
        if(self==null||w!=self.world||a!=self.actor||!self.server.method_18854()||self.spent||!ordinary())return;
        try{
            int t=self.server.method_3780();
            if(self.staged!=null){self.close();return;}
            if(!inserted||!self.current(t)||!self.exactBall(projectile))return;
            // Use can happen in either hand; select only an unambiguous native stack matching this ball type.
            class_1268 hand=null;
            class_1799 stack=null;
            for(var q:class_1268.values()){
                var x=a.method_5998(q);
                if(x!=null&&!x.method_7960()&&x.method_7909() instanceof PokeBallItem ball
                    &&ball.getPokeBall()==projectile.getPokeBall()){
                    if(hand!=null)return;
                    hand=q;stack=x;
                }
            }
            if(stack!=null&&stack.method_7947()>0)self.staged=new Launch(projectile,stack,hand,stack.method_7947(),t);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){self.close();}
    }
    /** Only after the original native stack debit returns at the pinned Cobblemon use site. */
    public static void debited(class_1937 w,class_1657 a,class_1268 hand,class_1799 stack,int before,int amount){
        var self=ACTIVE.get();
        if(self==null||w!=self.world||a!=self.actor||!self.server.method_18854()||!ordinary())return;
        var launch=self.staged;
        self.staged=null;
        if(launch==null||self.spent)return;
        try{
            int t=self.server.method_3780();
            if(launch.tick()!=t||launch.hand()!=hand||launch.stack()!=stack||a.method_5998(hand)!=stack
                ||launch.count()!=before||!oneDebit(before,stack.method_7947(),amount)
                ||!self.current(t)||!self.exactBall(launch.ball()))return;
            self.spent=true;
            self.accepted=new DebitedThrow(self.entered,launch,self.actor);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){self.close();}
    }
    static boolean oneDebit(int before,int after,int amount){return amount==1&&before>0&&after>=0&&after==before-1;}
    private boolean exactBall(EmptyPokeBallEntity b){
        return b!=null&&id(b.method_5667())&&!b.method_31481()&&b.method_37908()==world
            &&world.method_14190(b.method_5667())==b&&b.method_24921()==actor;
    }
    /** Consume only against the same actual native capture event actor/ball and active exact reservation. */
    DebitedThrow take(UUID reservation,class_3222 a,EmptyPokeBallEntity ball){
        var observed=accepted;
        try{
            if(observed==null||closed||ACTIVE.get()!=this||!server.method_18854()||!observed.matches(reservation,a,ball))return null;
            accepted=null;
            return current(server.method_3780())?observed:null;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();return null;}
    }
    @Override public void close(){closed=true;ACTIVE.compareAndSet(this,null);}
}
