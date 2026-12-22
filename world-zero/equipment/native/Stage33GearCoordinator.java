package origins.equipment;

import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.Stage33NativeOwnerFence;

/** Concrete Stage33 equipment lane joining the common owner lock, paid title, native 41+4 write
 * and exact signed saved-file receipt. No mounted host, key or native callback is provisioned. */
final class Stage33GearCoordinator {
    private static final String ACTIVE_RUNTIME=null;
    interface DurableLane{
        boolean currentStarted(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m,String intentSha);
        boolean priorSettled(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark previous,Stage33GearOperationReceipt.Mark next);
        boolean freshVirtualInventory(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m);
        Stage33GearSlotProjection.Authority titles(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m);
        Path playerdata(class_3218 w);
        boolean durableStillFrozen(Stage33GearOperationReceipt.Mark m,String intentSha);
        /** Receipt submission is durable, not a client acknowledgement or permission to release. */
        boolean durableAccept(Receipt receipt);
        void quarantine(Stage33GearOperationReceipt.Mark m);
    }
    record Receipt(Stage33GearOperationReceipt.Mark mark,String planSha,byte[] payload,byte[] tag){
        Receipt{payload=payload.clone();tag=tag.clone();}
        @Override public byte[] payload(){return payload.clone();}
        @Override public byte[] tag(){return tag.clone();}
    }
    private final Stage33NativeOwnerFence shared;private final DurableLane lane;private final SecretKey receiptKey;
    private final AttachmentType<Map<String,class_1799>> gear;private final AttachmentType<Stage33GearOperationReceipt.Mark> operation;
    private Stage33GearCoordinator(Stage33NativeOwnerFence f,DurableLane lane,SecretKey key,AttachmentType<Map<String,class_1799>> g,AttachmentType<Stage33GearOperationReceipt.Mark> o){shared=f;this.lane=lane;receiptKey=key;gear=g;operation=o;}
    static Stage33GearCoordinator candidate(boolean requested,String runtime,Stage33NativeOwnerFence f,DurableLane lane,SecretKey key,
            AttachmentType<Map<String,class_1799>> g,AttachmentType<Stage33GearOperationReceipt.Mark> o){
        if(!requested)return null;
        if(ACTIVE_RUNTIME==null||!ACTIVE_RUNTIME.equals(runtime)||f==null||lane==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||
            key.getEncoded()==null||key.getEncoded().length!=32||!Stage33GearNativeWriter.gearDescriptor(g)||!Stage33GearNativeWriter.operationDescriptor(o))
            throw new IllegalStateException("no reviewed active stage33 equipment composition");
        return new Stage33GearCoordinator(f,lane,key,g,o);
    }
    static String planSha(Stage33GearOperationReceipt.Mark m){
        if(!Stage33GearOperationReceipt.valid(m))return null;
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Stage33GearOperationWire.planCanonical(m)));}
        catch(Exception refused){return null;}
    }
    static final class Work{
        private final Stage33GearCoordinator coordinator;private final Stage33NativeOwnerFence.WriteToken token;
        private final Stage33GearNativeWriter writer;private final Stage33GearNativeWriter.Ticket ticket;private final String intent;
        private boolean attempted;
        private Work(Stage33GearCoordinator c,Stage33NativeOwnerFence.WriteToken t,Stage33GearNativeWriter w,Stage33GearNativeWriter.Ticket ticket,String s){coordinator=c;token=t;writer=w;this.ticket=ticket;intent=s;}
        private synchronized boolean once(){if(attempted)return false;attempted=true;return true;}
    }
    private void quarantine(Stage33NativeOwnerFence.WriteToken token,Stage33GearOperationReceipt.Mark m){shared.quarantine(token);lane.quarantine(m);}
    Work dispatch(class_3218 world,class_3222 owner,Stage33GearOperationReceipt.Mark mark)throws Exception{
        if(world==null||owner==null||!world.method_8503().method_18854()||!Stage33GearOperationReceipt.valid(mark)||!owner.method_5667().equals(mark.scope().owner()))return null;
        String intent=planSha(mark);
        if(intent==null||!lane.currentStarted(world,owner,mark,intent)||!lane.durableStillFrozen(mark,intent))return null;
        var token=shared.claim(owner,"GEAR",mark.scope().nonce(),intent);if(token==null)return null;
        try{
            var guard=new Stage33GearNativeWriter.Host(){
                private boolean held(Stage33GearOperationReceipt.Mark m){return mark.equals(m)&&shared.stillFrozen(token)&&lane.durableStillFrozen(mark,intent);}
                public boolean exactFrozenStarted(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m,String activeRuntime){return w==world&&p==owner&&held(m)&&lane.currentStarted(w,p,m,intent);}
                public boolean priorSettled(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark old,Stage33GearOperationReceipt.Mark next){return w==world&&p==owner&&held(next)&&lane.priorSettled(w,p,old,next);}
                public boolean freshVirtualInventory(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m){return w==world&&p==owner&&held(m)&&lane.freshVirtualInventory(w,p,m);}
                public Stage33GearSlotProjection.Authority titles(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m){return w==world&&p==owner&&held(m)?lane.titles(w,p,m):null;}
                public Path playerdata(class_3218 w){return w==world?lane.playerdata(w):null;}
                public boolean stillFrozen(Stage33GearNativeWriter.Ticket t){return t!=null&&held(t.mark());}
                public void quarantine(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m){Stage33GearCoordinator.this.quarantine(token,m);}
            };
            var writer=Stage33GearNativeWriter.candidate(true,guard,gear,operation);var ticket=writer.begin(world,owner,mark);
            if(ticket==null){quarantine(token,mark);return null;}return new Work(this,token,writer,ticket,intent);
        }catch(Exception|LinkageError uncertain){quarantine(token,mark);throw uncertain;}
    }
    boolean verifyAndSubmit(Work work)throws Exception{
        if(work==null||work.coordinator!=this||Thread.currentThread()==work.ticket.nativeThread()||!work.once())return false;
        var mark=work.ticket.mark();
        try{
            if(!shared.stillFrozen(work.token)||!lane.durableStillFrozen(mark,work.intent)){quarantine(work.token,mark);return false;}
            var proof=work.writer.verify(work.ticket);if(proof==null){quarantine(work.token,mark);return false;}
            var receipt=new Receipt(mark,work.intent,Stage33GearOperationWire.payload(proof),Stage33GearOperationWire.seal(proof,receiptKey));
            if(!shared.stillFrozen(work.token)||!lane.durableStillFrozen(mark,work.intent)||!lane.durableAccept(receipt)){quarantine(work.token,mark);return false;}
            // Common fence is released only by the separate coordinator-signed SETTLED permit.
            return true;
        }catch(Exception|LinkageError uncertain){quarantine(work.token,mark);throw uncertain;}
    }
}
