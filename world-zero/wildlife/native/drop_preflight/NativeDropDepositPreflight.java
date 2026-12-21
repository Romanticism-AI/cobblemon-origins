package origins.wilddrops;

import com.mojang.serialization.JsonOps;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_6903;
import net.minecraft.class_7822;
import net.minecraft.class_8609;
import static origins.wilddrops.NativeDropDepositEvidence.Scope;

/** OFF one-unit read-only live preflight. No inventory debit, marker, save writer or authority. */
final class NativeDropDepositPreflight {
    record Review(Scope scope,class_7822 nativeSignedSession,Object exactOptIn,long savedTick){}
    interface Host {
        /** Independently authenticated exact current private world, closed vault
         * service, current issued account/session and sealed primary save before-image.
         * No client slot metadata, label or score can supply this authority. */
        Review current(class_3218 world,class_3222 owner,UUID request);
    }
    static final class Preview {
        private final NativeDropDepositPreflight reader;
        private final class_3218 world;
        private final class_3222 player;
        private final class_3244 connection;
        private final class_2535 transport;
        private final Review exact;
        private final class_1799[] before;
        private final AtomicBoolean used=new AtomicBoolean();
        private Preview(NativeDropDepositPreflight r,class_3218 w,class_3222 p,class_3244 c,class_2535 t,
                Review exact,class_1799[] before){reader=r;world=w;player=p;connection=c;transport=t;this.exact=exact;this.before=before;}
    }
    private final NativeDropCapacityRead.Index index;
    private final Host host;
    private final Field transport;
    private boolean reading;
    private NativeDropDepositPreflight(NativeDropCapacityRead.Index i,Host h,Field f){index=i;host=h;transport=f;}
    static NativeDropDepositPreflight reviewed(boolean requested,byte[] policy,Host host)throws ReflectiveOperationException{
        if(!requested||host==null)return null;
        var f=class_8609.class.getDeclaredField("field_45013");
        if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
        return new NativeDropDepositPreflight(new NativeDropCapacityRead.Index(policy),host,f);
    }
    Preview preview(class_3218 w,class_3222 p,UUID request){
        if(w==null||p==null||request==null||reading||!w.method_8503().method_18854())return null;
        reading=true;
        try{
            var h=p.field_13987;if(h==null)return null;
            var c=(class_2535)transport.get(h);var signed=p.method_45163();
            if(!secure(w,p,h,c,signed))return null;
            var review=host.current(w,p,request);
            if(!valid(review,w,p,signed,request))return null;
            var before=snapshot(p);
            var scope=review.scope();
            var item=index.decode(class_6903.method_46632(JsonOps.INSTANCE,w.method_30349()),scope.item());
            if(!matches(before,scope.slot(),scope.oldCount(),item)
                    ||!sameReview(review,host.current(w,p,request))||!secure(w,p,h,c,signed)
                    ||!valid(review,w,p,signed,request)||!same(before,snapshot(p)))return null;
            return new Preview(this,w,p,h,c,review,before);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
        finally{reading=false;}
    }
    /** A future trusted host may consume the read-only scope once in this same
     * authenticated saved-world tick. This is not a native debit authorization. */
    Scope take(Preview preview){
        if(preview==null||preview.reader!=this||reading||!preview.world.method_8503().method_18854()
            ||!preview.used.compareAndSet(false,true))return null;
        reading=true;
        try{
            var w=preview.world;var p=preview.player;var r=preview.exact;var scope=r.scope();
            if(!secure(w,p,preview.connection,preview.transport,r.nativeSignedSession())||!valid(r,w,p,r.nativeSignedSession(),scope.request())
                ||!sameReview(r,host.current(w,p,scope.request()))||!same(preview.before,snapshot(p))
                ||!secure(w,p,preview.connection,preview.transport,r.nativeSignedSession())
                ||!valid(r,w,p,r.nativeSignedSession(),scope.request()))return null;
            return scope;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
        finally{reading=false;}
    }

    private boolean valid(Review r,class_3218 w,class_3222 p,class_7822 signed,UUID request){
        if(r==null||r.scope()==null||r.nativeSignedSession()!=signed||r.exactOptIn()==null
                ||r.savedTick()<0||r.savedTick()!=w.method_8510())return false;
        var s=r.scope();
        return request.equals(s.request())&&p.method_5667().equals(s.owner())&&signed.comp_1085().equals(s.session())
            &&s.world()!=null&&!s.world().equals(new UUID(0,0))&&!request.equals(new UUID(0,0))
            &&!s.world().equals(s.owner())&&!s.world().equals(s.session())&&!s.world().equals(request)
            &&!s.owner().equals(s.session())&&!s.owner().equals(request)&&!s.session().equals(request)&&s.slot()>=0&&s.slot()<36&&s.oldCount()>=1&&s.oldCount()<=64
            &&s.beforeGeneration()>=0&&s.beforeGeneration()!=Long.MAX_VALUE&&s.beforeDigest()!=null&&s.beforeDigest().matches("[a-f0-9]{64}")
            &&s.unitFingerprint()!=null&&s.unitFingerprint().equals(index.unitFingerprint(s.item()));
    }
    static boolean sameReview(Review a,Review b){
        return a!=null&&b!=null&&a.scope().equals(b.scope())&&a.nativeSignedSession()==b.nativeSignedSession()
            &&a.exactOptIn()==b.exactOptIn()&&a.savedTick()==b.savedTick();
    }
    private boolean secure(class_3218 w,class_3222 p,class_3244 h,class_2535 c,class_7822 signed)throws IllegalAccessException{
        var s=w.method_8503();
        if(!(s instanceof class_3176 d)||!s.method_18854()||!s.method_3828()||!s.method_3860()||!s.method_43500()
            ||s.method_3724()||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)
            ||p.method_37908()!=w||p.method_31481()||!p.method_5805()||p.field_13974.method_14257()!=class_1934.field_9216
            ||h==null||c==null||signed==null||signed.method_51466()||signed.comp_1085()==null||signed.comp_1085().equals(new UUID(0,0))
            ||p.field_13987!=h||h.method_32311()!=p||transport.get(h)!=c||p.method_45163()!=signed
            ||!c.method_10758()||!c.method_10771()||c.method_10756())return false;
        var cfg=d.method_16705();var profile=p.method_7334();var peer=c.method_10755();var manager=s.method_3760();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806&&!cfg.field_44985
            &&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())&&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)
            &&profile!=null&&p.method_5667().equals(profile.getId())&&manager.method_14614()
            &&manager.method_14602(p.method_5667())==p&&manager.method_14587(profile)&&!manager.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private static class_1799[] snapshot(class_3222 p){
        var out=new class_1799[41];var inv=p.method_31548();
        for(int i=0;i<out.length;i++)out[i]=inv.method_5438(i).method_7972();
        return out;
    }
    static boolean matches(class_1799[] inventory,int slot,int count,class_1799 definition){
        if(inventory==null||inventory.length!=41||slot<0||slot>=36||count<1||count>64||definition==null
            ||definition.method_7960()||definition.method_7947()!=1||definition.method_7914()!=64)return false;
        for(var item:inventory)if(item==null||!item.method_7960()&&(item.method_7947()<1||item.method_7947()>item.method_7914()))return false;
        var chosen=inventory[slot];
        return !chosen.method_7960()&&chosen.method_7947()==count&&class_1799.method_31577(chosen,definition);
    }
    static boolean same(class_1799[] a,class_1799[] b){
        if(a==null||b==null||a.length!=41||b.length!=41)return false;
        for(int i=0;i<41;i++)if(a[i]==null||b[i]==null||!class_1799.method_7973(a[i],b[i]))return false;
        return true;
    }
}
