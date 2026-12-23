package origins.partybond.root;
import java.util.ArrayDeque;
/** Reviewed native-readback-fed Ore Plating; no stock inventory/equipment mutation. */
final class CorrectedAronPlateBank {
 private final ArrayDeque<Long> expires=new ArrayDeque<>();private long observed=-1,ready=0;private int half;
 private boolean at(long now){if(now<observed||now<0||now>Long.MAX_VALUE-240)return false;observed=now;while(!expires.isEmpty()&&expires.peekFirst()<=now)expires.removeFirst();return true;}
 boolean positive(long now){
  if(!at(now))return false;
  if(expires.size()>=2||now<ready){half=0;return false;}
  if(++half==2){expires.addLast(now+200);half=0;ready=now+80;return true;}return false;
 }
 int percent(long now){return !at(now)?0:expires.isEmpty()?20:32;}
 boolean consume(long now,int expected){if(percent(now)!=expected)return false;if(expected==32)expires.removeFirst();return expected==20||expected==32;}
 int size(long now){return at(now)?expires.size():-1;}
 void clear(){expires.clear();half=0;ready=0;}
}
