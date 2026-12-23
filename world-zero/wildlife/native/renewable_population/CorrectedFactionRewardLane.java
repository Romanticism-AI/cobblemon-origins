package origins.nativeproof;
import java.util.*;
import java.util.function.BooleanSupplier;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Actual corrected faction maximum-health lease, same native modifier ID, never duplicate stacks. */
public final class CorrectedFactionRewardLane {
 public record Signed(Map<String,String> scope,String realm,UUID faction,UUID actor,UUID session,int basis,long observed,long expires,String proof,String tag){public Signed{scope=Map.copyOf(scope);}}
 public interface Host{
  boolean reviewReady(CorrectedOriginScope scope,MinecraftServer server,class_3218 world);
  Signed claim(CorrectedOriginScope scope,class_3222 player,long now);
  boolean exactCurrent(CorrectedOriginScope scope,class_3218 world,class_3222 player,Signed claim,long now);
  default boolean arm(CorrectedWoodlandRuntimeComposition.Token token){return false;}
  default boolean tickMembership(){return false;}
  default void close(){}
 }
 private final CorrectedOriginScope scope;private final class_3218 world;private final Host host;private final BooleanSupplier active;private final SelectedFactionHealthLease lease;private boolean retired;
 private CorrectedFactionRewardLane(CorrectedOriginScope scope,class_3218 w,Host host,BooleanSupplier a,byte[] key,String pin){this.scope=scope;world=w;this.host=host;active=a;lease=SelectedFactionHealthLease.candidate(true,new SelectedFactionHealthLease.Host(){
  public boolean exactSelectedCurrent(class_3218 actual,class_3222 p,SelectedFactionHealthLease.Claim c,long tick){return !retired&&active.getAsBoolean()&&actual==world&&scope.fields().equals(c.scope())&&host.exactCurrent(scope,actual,p,new Signed(c.scope(),c.realm(),c.faction(),c.actor(),c.session(),c.basis(),c.observed(),c.expires(),c.proof(),null),tick);}
 },key,pin);}
 public static CorrectedFactionRewardLane candidate(boolean explicit,CorrectedOriginScope scope,class_3218 w,Host host,BooleanSupplier active,byte[] key,String pin){if(!explicit||scope==null||!scope.exact()||w==null||host==null||active==null||key==null||key.length!=32||Arrays.equals(key,new byte[32])||!SelectedFactionHealthLease.sha(key).equals(pin)||!active.getAsBoolean()||!host.reviewReady(scope,w.method_8503(),w))return null;var lane=new CorrectedFactionRewardLane(scope,w,host,active,key,pin);return lane.lease==null?null:lane;}
 public boolean ready(){return !retired&&lease!=null&&active.getAsBoolean()&&world.method_8503().method_18854();}
 public void reconcile(class_3222 actor){
  if(!ready()||actor==null)throw new IllegalStateException("faction lane not current");long tick=world.method_8510();var q=host.claim(scope,actor,tick);
  SelectedFactionHealthLease.Claim c=q==null||!q.scope().equals(scope.fields())?null:new SelectedFactionHealthLease.Claim(q.scope(),q.realm(),q.faction(),q.actor(),q.session(),q.basis(),q.observed(),q.expires(),q.proof());
  var result=lease.reconcile(world,actor,c,c==null?null:q.tag());if(result==FactionHealthNativeLease.Result.FOREIGN||result==FactionHealthNativeLease.Result.HELD)throw new IllegalStateException("faction modifier foreign/uncertain");
 }
 public void tick(){if(!ready()||!host.tickMembership())throw new IllegalStateException("faction lane or native membership authority not current");lease.expire(world);for(var p:world.method_18456())reconcile(p);}
 public void retire(){if(retired)return;retired=true;host.close();if(world.method_8503().method_18854())lease.expire(world);else world.method_8503().execute(()->lease.expire(world));}
}
