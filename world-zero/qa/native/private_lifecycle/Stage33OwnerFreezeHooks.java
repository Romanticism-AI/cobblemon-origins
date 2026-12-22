package origins.qa.lifecycle;

import java.util.*;
import net.minecraft.class_1542;
import net.minecraft.class_1657;
import net.minecraft.class_2626;
import net.minecraft.class_2735;
import net.minecraft.class_2338;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;

/** Shared guard for actual player packet ingress and world pickup while a save lease is held.
 * Optional transformed targets must all be present before the host may install. */
public final class Stage33OwnerFreezeHooks {
    public interface PacketsMounted{}
    public interface PickupMounted{}
    public interface DamageMounted{}
    private static final IdentityHashMap<MinecraftServer,Stage33NativeOwnerFence> HOSTS=new IdentityHashMap<>();
    private static final IdentityHashMap<MinecraftServer,CorrectedNativeOwnerFence> CORRECTED=new IdentityHashMap<>();
    static synchronized boolean attach(MinecraftServer s,Stage33RuntimeComposition.Scope scope,Stage33NativeOwnerFence f){
        if(s==null||f==null||!s.method_18854()||!f.accepts(s,scope)||HOSTS.containsKey(s)||CORRECTED.containsKey(s)||
            !PacketsMounted.class.isAssignableFrom(class_3244.class)||!PickupMounted.class.isAssignableFrom(class_1542.class)||
            !DamageMounted.class.isAssignableFrom(class_3222.class))return false;
        HOSTS.put(s,f);return true;
    }
    /** Separate explicitly approved corrected scope, never a legacy lease conversion. */
    public static synchronized boolean attachCorrected(MinecraftServer s,CorrectedNativeOwnerFence.Scope scope,CorrectedNativeOwnerFence f){
        if(s==null||f==null||!s.method_18854()||!f.accepts(s,scope)||HOSTS.containsKey(s)||CORRECTED.containsKey(s)||
            !PacketsMounted.class.isAssignableFrom(class_3244.class)||!PickupMounted.class.isAssignableFrom(class_1542.class)||
            !DamageMounted.class.isAssignableFrom(class_3222.class))return false;
        CORRECTED.put(s,f);return true;
    }
    public static synchronized boolean installedCorrected(MinecraftServer s,CorrectedNativeOwnerFence.Scope scope){
        var f=CORRECTED.get(s);return f!=null&&s.method_18854()&&f.accepts(s,scope);
    }
    public static synchronized boolean installedCorrectedExact(MinecraftServer s,CorrectedNativeOwnerFence f){return s!=null&&f!=null&&s.method_18854()&&CORRECTED.get(s)==f&&f.accepts(s,f.scope());}
    public static synchronized void retireCorrected(MinecraftServer s,CorrectedNativeOwnerFence f){
        if(CORRECTED.get(s)==f&&!f.anyFrozen())CORRECTED.remove(s);
    }
    static synchronized void retire(MinecraftServer s,Stage33NativeOwnerFence f){
        // An unresolved mutation remains quarantined, never silently reopened by adapter retirement.
        if(HOSTS.get(s)==f&&!f.anyFrozen())HOSTS.remove(s);
    }
    /** Public read-only readiness observation. Cannot create, attach, or
     * replace a fence; the existing independently reviewed exact runtime must
     * already have installed this specific server/world/deployment identity. */
    public static synchronized boolean installedExact(MinecraftServer s,UUID deployment,UUID world,String activeRuntime){
        if(s==null||!s.method_18854())return false;
        var f=HOSTS.get(s);var scope=new Stage33RuntimeComposition.Scope(deployment,world,Stage33RuntimeComposition.STAGE,Stage33RuntimeComposition.GEOMETRY,Stage33RuntimeComposition.PACKSET,activeRuntime);
        return f!=null&&scope.valid()&&f.accepts(s,scope);
    }
    private static Stage33NativeOwnerFence lookup(class_1657 player){
        if(!(player instanceof class_3222 p)||p.method_37908()==null)return null;
        var s=p.method_37908().method_8503();if(s==null||!s.method_18854())return null;
        synchronized(Stage33OwnerFreezeHooks.class){return HOSTS.get(s);}
    }
    private static CorrectedNativeOwnerFence corrected(class_1657 player){
        if(!(player instanceof class_3222 p)||p.method_37908()==null)return null;
        var s=p.method_37908().method_8503();if(s==null||!s.method_18854())return null;
        synchronized(Stage33OwnerFreezeHooks.class){return CORRECTED.get(s);}
    }
    public static boolean frozen(class_1657 player){if(origins.equipment.CorrectedGearDeathRetention.frozen(player))return true;var f=lookup(player);var c=corrected(player);return f!=null&&f.frozen(player.method_5667())||c!=null&&c.frozen(player.method_5667());}
    public static boolean denyPickup(class_1542 item,class_1657 player){
        if(origins.equipment.CorrectedGearDeathRetention.frozen(player))return true;var c=corrected(player);
        // A returned corrected capture item can never escape its exact original
        // paid pickup seat, including between throw settlement and return lease.
        if(origins.nativeproof.CorrectedCaptureNativeObserver.knownMissReturn(item))
            return !(c!=null&&player instanceof class_3222 p&&c.paidReturnPickup(p,item));if(c!=null&&c.frozen(player.method_5667()))return !(player instanceof class_3222 p&&c.paidReturnPickup(p,item));
        var f=lookup(player);if(f==null||!f.frozen(player.method_5667()))return false;
        return !(player instanceof class_3222 p&&f.paidReturnPickup(p,item));
    }
    public static boolean denyUse(class_3222 p,net.minecraft.class_1268 hand){
        if(origins.equipment.CorrectedGearDeathRetention.frozen(p))return denyPacket(p);var c=corrected(p);if(c!=null&&c.frozen(p.method_5667())){if(c.paidThrowInput(p,hand))return false;return denyPacket(p);}
        var f=lookup(p);
        if(f==null||!f.frozen(p.method_5667()))return false;
        if(f.paidThrowInput(p,hand))return false;
        return denyPacket(p);
    }
    public static boolean denyPacket(class_3222 p){
        if(!frozen(p))return false;
        // Authoritative server-side inventory and hotbar correction; not a new mutation.
        if(p.field_13987!=null&&p.field_7512!=null){p.field_7512.method_34252();p.field_13987.method_14364(new class_2735(p.method_31548().field_7545));}
        return true;
    }
    public static void resyncBlock(class_3222 p,class_2338 pos){
        if(p==null||pos==null||p.field_13987==null)return;var world=p.method_51469();if(world.method_8398().method_12123(pos.method_10263()>>4,pos.method_10260()>>4))
            p.field_13987.method_14364(new class_2626(world,pos));
    }
    public static void naturalDamage(class_3222 p){
        origins.equipment.CorrectedGearDeathRetention.externalMutation(p);var f=lookup(p);if(f!=null&&f.frozen(p.method_5667()))f.externalMutation(p.method_5667());
        var c=corrected(p);if(c!=null&&c.frozen(p.method_5667()))c.externalMutation(p.method_5667());
        // Never suppress damage or grant a combat immunity window.
    }
    private Stage33OwnerFreezeHooks(){}
}
