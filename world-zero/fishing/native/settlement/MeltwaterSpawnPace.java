package origins.fishing;
import java.util.UUID;
/** Closed in-memory pacing complement to independently durable whole-site renewal. */
final class MeltwaterSpawnPace{
 private enum State{OPEN,ATTEMPT,OCCUPIED,QUARANTINED}
 private State state=State.OPEN;private long next=-1,observed=-1;private UUID lastBobber,retained;
 boolean available(long now){if(now<0||now<observed||now>Long.MAX_VALUE-F005ManagedHandoff.COOLDOWN)return false;observed=now;return state==State.OPEN&&now>=next;}
 boolean begin(UUID bobber,long now){if(bobber==null||bobber.equals(lastBobber)||!available(now))return false;lastBobber=bobber;next=now+F005ManagedHandoff.COOLDOWN;state=State.ATTEMPT;return true;}
 void spawned(UUID entity){if(state!=State.ATTEMPT||entity==null||entity.equals(lastBobber)){state=State.QUARANTINED;return;}retained=entity;state=State.OCCUPIED;}
 void finishEmpty(boolean exactAbsence){if(state!=State.ATTEMPT||!exactAbsence){state=State.QUARANTINED;return;}state=State.OPEN;}
 boolean terminal(UUID entity,long now,boolean independentlyNativeTerminal){if(state!=State.OCCUPIED||entity==null||!entity.equals(retained)||!independentlyNativeTerminal||now<observed||now<0)return false;observed=now;retained=null;state=State.OPEN;return true;}
 UUID retained(){return retained;}
}
