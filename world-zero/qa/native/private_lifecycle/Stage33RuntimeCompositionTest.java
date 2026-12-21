package origins.qa.lifecycle;
import java.util.*;
final class Stage33RuntimeCompositionTest{
 static int count;static void need(boolean ok){if(!ok)throw new AssertionError("case "+count);count++;}
 public static void main(String[] args)throws Exception{
  var f=new Stage33RuntimeComposition.Fence();var n=new int[1];need(!f.active());need(f.attach(List.of(()->{need(!f.active());n[0]++;},()->{need(!f.active());n[0]++;})));need(f.active()&&n[0]==2);need(!f.attach(List.of(()->n[0]++)));f.retire();need(!f.active()&&!f.attach(List.of(()->{})));
  var bad=new Stage33RuntimeComposition.Fence();need(!bad.attach(List.of(()->n[0]++,()->{throw new IllegalStateException();},()->n[0]++)));need(!bad.active()&&!bad.attach(List.of(()->{})));
  var scope=new Stage33RuntimeComposition.Scope(new UUID(0,1),new UUID(0,2),Stage33RuntimeComposition.STAGE,Stage33RuntimeComposition.GEOMETRY,Stage33RuntimeComposition.PACKSET,"a".repeat(64));var common=new Object();var parts=new EnumMap<Stage33RuntimeComposition.Kind,Stage33RuntimeComposition.Prepared>(Stage33RuntimeComposition.Kind.class);
  int i=1;for(var k:Stage33RuntimeComposition.Kind.values())parts.put(k,new Stage33RuntimeComposition.Prepared(k,scope,String.format("%064x",i++),common,new Object()));need(Stage33RuntimeComposition.exactPrepared(scope,common,parts));parts.remove(Stage33RuntimeComposition.Kind.CAPTURE);need(!Stage33RuntimeComposition.exactPrepared(scope,common,parts));
  need(Stage33RuntimeComposition.register(false,null,null,null,null,null)==null);try{Stage33RuntimeComposition.register(true,null,scope,null,null,null);throw new AssertionError("missing active runtime");}catch(java.io.IOException expected){count++;}
  System.out.println("PASS "+count+" exact composition readiness and partial-registration inert refusals; no active world or native listeners");
 }
}
