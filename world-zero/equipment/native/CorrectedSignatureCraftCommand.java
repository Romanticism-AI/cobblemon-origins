package origins.equipment;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.tree.CommandNode;
import java.util.*;

/** Native player-facing signature recipes. Only four implemented routes are exposed;
 * all other 90-family design rows remain review-only, not craftable aliases. */
final class CorrectedSignatureCraftCommand{
 interface Access<S>{
  boolean atCourt(S source);Set<String> available(S source);Stage33GearCommand.Result request(S source,String recipe);void feedback(S source,String message);
 }
 static <S> void add(CommandNode<S> root,Access<S> a){
  if(root==null||!"originsgear".equals(root.getName())||a==null||root.getChild("signature")!=null)throw new IllegalArgumentException("exclusive signature command");
  var main=LiteralArgumentBuilder.<S>literal("signature").requires(a::atCourt).executes(c->show(a,c.getSource()));
  for(String item:List.of("trackplate_greaves","pursuit_horn")){
   var group=LiteralArgumentBuilder.<S>literal(item);
   for(boolean rare:List.of(false,true)){String recipe="origins:signature_workshop/v1/"+(item.startsWith("trackplate")?"f028":"f075")+"/"+item+"/"+(rare?"rare_substitution":"common_only")+"/q"+(item.startsWith("trackplate")?1:3);if(CorrectedSignaturePilotPolicy.rule(recipe)==null)throw new IllegalStateException("unknown exact pilot");
    group.then(LiteralArgumentBuilder.<S>literal(rare?"rare":"common").executes(c->request(a,c.getSource(),recipe)));
   }main.then(group);
  }
  root.addChild(main.build());
 }
 private static <S> int show(Access<S> a,S s){
  if(!a.atCourt(s))return 0;var routes=a.available(s);if(routes==null||routes.size()>4)return 0;
  a.feedback(s,"Signature equipment — matching active Bond, earned rank, regional paid practice and exact resources apply.");
  for(String recipe:new TreeSet<>(routes)){var r=CorrectedSignaturePilotPolicy.rule(recipe);if(r==null)return 0;String slug=r.item().substring(r.item().lastIndexOf('/')+1);a.feedback(s,"/originsgear signature "+slug+" "+(recipe.contains("rare_substitution")?"rare":"common")+" [Quality "+r.grade()+", Lv"+r.level()+"]");}
  if(routes.isEmpty())a.feedback(s,"No currently implemented signature recipe for your active Bond and realm.");return 1;
 }
 private static <S> int request(Access<S> a,S s,String recipe){
  if(!a.atCourt(s)||CorrectedSignaturePilotPolicy.rule(recipe)==null)return 0;var status=a.request(s,recipe);
  if(status==Stage33GearCommand.Result.QUEUED){a.feedback(s,"Signature craft requested. Wait for the saved item and material confirmation.");return 1;}
  a.feedback(s,status==Stage33GearCommand.Result.BUSY?"Another inventory operation is being verified.":"Signature craft refused. Check Bond affinity, rank, paid practice, exact materials and free bag space.");return 0;
 }
 private CorrectedSignatureCraftCommand(){}
}
