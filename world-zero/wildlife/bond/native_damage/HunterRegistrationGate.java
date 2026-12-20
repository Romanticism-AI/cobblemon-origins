package origins.partybond.root;

import java.util.function.BooleanSupplier;

/** Pure identity-scoped slot for an append-only callback bank. No Fabric, thread or world writes. */
final class HunterRegistrationGate<T> {
    record Lease(Object server,Object world,Object actor,Object connection,Object exactTarget,
                 Object nativeSession,Object authorization,long generation) {
        boolean valid(){
            return server!=null&&world!=null&&actor!=null&&connection!=null&&exactTarget!=null&&actor!=exactTarget
                &&nativeSession!=null&&authorization!=null&&generation>0;
        }
    }
    private record Slot<T>(Lease lease,T owner) {}
    private enum Registration { NEW, INSTALLED, POISONED }
    private Slot<T> active;
    private Registration registration=Registration.NEW;
    private long lastAttempt;
    private boolean arming;

    /** Reserve once, never retry a partially wired append-only listener bank. No callback is live
     * before the independently attested lease is checked again and the exact owner is published. */
    synchronized boolean arm(Lease lease,T owner,BooleanSupplier approved,Runnable install){
        if(lease==null||!lease.valid()||owner==null||approved==null||install==null||arming||active!=null
            ||registration==Registration.POISONED||lease.generation<=lastAttempt)return false;
        arming=true;
        try{
            if(!approved.getAsBoolean())return false;
            lastAttempt=lease.generation;
            if(registration==Registration.NEW){
                registration=Registration.POISONED;
                install.run();
                registration=Registration.INSTALLED;
            }
            if(!approved.getAsBoolean())return false;
            active=new Slot<>(lease,owner);
            return true;
        }catch(RuntimeException|LinkageError refused){
            return false;
        }finally{arming=false;}
    }
    synchronized boolean free(){return !arming&&active==null&&registration!=Registration.POISONED;}
    synchronized boolean owns(T owner){return active!=null&&owner!=null&&active.owner==owner;}
    synchronized T owner(){return active==null?null:active.owner;}
    synchronized T world(Object server,Object world) {
        return active!=null&&active.lease.server==server&&active.lease.world==world?active.owner:null;
    }
    synchronized T retire(T owner) { return owns(owner)?remove():null; }
    synchronized T disconnect(Object server,Object handler) {
        return active!=null&&active.lease.server==server&&active.lease.connection==handler?remove():null;
    }
    synchronized T leaveWorld(Object world,Object entity) {
        return active!=null&&active.lease.world==world&&(active.lease.exactTarget==entity||active.lease.actor==entity)?remove():null;
    }
    synchronized T stop(Object server) {
        return active!=null&&active.lease.server==server?remove():null;
    }
    private T remove(){var removed=active;active=null;return removed.owner;}
}
