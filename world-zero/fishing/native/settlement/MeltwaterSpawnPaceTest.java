package origins.fishing;
import java.util.UUID;
final class MeltwaterSpawnPaceTest{
 static void need(boolean b){if(!b)throw new AssertionError("Meltwater pacing");}
 public static void main(String[] args){
  var p=new MeltwaterSpawnPace();UUID b=new UUID(0,1),e=new UUID(0,2),b2=new UUID(0,3);
  need(p.available(100)&&p.begin(b,100));need(!p.begin(b2,101));p.spawned(e);
  need(!p.available(700)&&!p.terminal(e,700,false)&&!p.terminal(b2,700,true));need(p.terminal(e,700,true));need(!p.begin(b,700));need(p.begin(b2,700));p.finishEmpty(true);need(!p.available(1299)&&p.available(1300));
  var q=new MeltwaterSpawnPace();need(q.begin(b,10));q.finishEmpty(false);need(!q.available(1000));
  var v=new MeltwaterSpawnPace();need(v.begin(b,20));v.spawned(e);need(v.terminal(e,21,true));need(!v.available(619)&&v.available(620));
  System.out.println("PASS: 600t shared opportunity pacing, terminal identity, no duplicate or uncertain retry");
 }
}
