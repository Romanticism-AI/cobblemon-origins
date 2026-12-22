package origins.equipment;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.tree.CommandNode;
import java.util.*;

/** Adds a distinct basic craft command to the already-reviewed originsgear tree.
 * A player controls only the item slug and requested minimum grade, not owner/serial/rank/nonce. */
final class CorrectedGearCraftCommand{
 record Recipe(String slug,String label,String profession,int tier,int frameCount,String frame,int commonCount,String common){
  boolean valid(){return slug!=null&&slug.matches("[a-z0-9_]{1,64}")&&label!=null&&!label.isBlank()&&label.length()<=96&&label.codePoints().noneMatch(Character::isISOControl)&&Set.of("Artisan","Blacksmith").contains(profession)&&tier>=1&&tier<=3&&frameCount>=1&&frameCount<=16&&commonCount>=1&&commonCount<=16&&frame!=null&&frame.matches("[a-z0-9_]{1,64}")&&common!=null&&common.matches("origins:[a-z0-9_]{1,96}");}
 }
 interface Access<S>{
  boolean atCourt(S source);
  List<Recipe> recipes(S source);
  Stage33GearCommand.Result request(S source,String slug,int minimumGrade);
  void feedback(S source,String message);
 }
 static <S> void add(CommandNode<S> root,Access<S> a){
  if(root==null||!"originsgear".equals(root.getName())||a==null||root.getChild("craft")!=null||root.getChild("recipes")!=null)throw new IllegalArgumentException("exclusive corrected native gear craft tree");
  var list=LiteralArgumentBuilder.<S>literal("recipes").requires(a::atCourt).executes(c->overview(a,c.getSource()));
  for(String prof:List.of("Artisan","Blacksmith"))list.then(LiteralArgumentBuilder.<S>literal(prof.toLowerCase(Locale.ROOT))
   .then(RequiredArgumentBuilder.<S,Integer>argument("tier",IntegerArgumentType.integer(1,3)).executes(c->recipes(a,c.getSource(),prof,IntegerArgumentType.getInteger(c,"tier")))));
  var craft=LiteralArgumentBuilder.<S>literal("craft").requires(a::atCourt)
   .then(RequiredArgumentBuilder.<S,String>argument("item_slug",StringArgumentType.word())
    .suggests((context,builder)->{if(a.atCourt(context.getSource())){var all=a.recipes(context.getSource());if(all!=null&&all.size()<=42)for(var r:all)if(r!=null&&r.valid()&&r.slug.startsWith(builder.getRemainingLowerCase()))builder.suggest(r.slug);}return builder.buildFuture();})
    .then(RequiredArgumentBuilder.<S,Integer>argument("minimum_grade",IntegerArgumentType.integer(1,3))
     .executes(c->request(a,c.getSource(),StringArgumentType.getString(c,"item_slug"),IntegerArgumentType.getInteger(c,"minimum_grade")))));
  root.addChild(list.build());root.addChild(craft.build());
 }
 private static <S> int overview(Access<S> a,S source){
  if(!a.atCourt(source))return 0;var rows=a.recipes(source);if(rows==null||rows.size()>42)return 0;
  a.feedback(source,"Regional equipment: Artisan and Blacksmith, Tiers I–III");
  for(String prof:List.of("Artisan","Blacksmith"))for(int i=1;i<=3;i++){final int tier=i;long n=rows.stream().filter(r->r!=null&&r.valid()&&prof.equals(r.profession())&&r.tier()==tier).count();a.feedback(source,"/originsgear recipes "+prof.toLowerCase(Locale.ROOT)+" "+tier+" ("+n+" recipes)");}
  return 1;
 }
 private static String human(String id){String[] parts=id.substring(id.lastIndexOf(':')+1).replaceFirst("^drop_(f[0-9]{3}|shared)_","").split("_");var b=new StringJoiner(" ");for(String p:parts)if(!p.isEmpty())b.add(Character.toUpperCase(p.charAt(0))+p.substring(1));return b.toString();}
 private static <S> int recipes(Access<S> a,S source,String profession,int tier){
  if(!a.atCourt(source))return 0;var rows=a.recipes(source);if(rows==null||rows.size()>42)return 0;var unique=new TreeMap<String,Recipe>();
  for(var r:rows)if(r==null||!r.valid()||unique.putIfAbsent(r.slug,r)!=null)return 0;
  a.feedback(source,profession+" Tier "+tier+" — minimum quality and earned rank apply");
  for(var r:unique.values())if(r.profession.equals(profession)&&r.tier==tier)a.feedback(source,r.label+": "+r.frameCount+" "+human(r.frame)+" + "+r.commonCount+" "+human(r.common)+" | "+r.slug);
  a.feedback(source,"/originsgear craft <item_slug> <minimum_grade>");return 1;
 }
 private static <S> int request(Access<S> a,S source,String slug,int min){
  if(!a.atCourt(source)||slug==null||!slug.matches("[a-z0-9_]{1,64}")||min<1||min>3)return 0;
  var r=a.request(source,slug,min);if(r==Stage33GearCommand.Result.QUEUED){a.feedback(source,"Craft requested. Wait for the saved item and material confirmation.");return 1;}
  if(r==Stage33GearCommand.Result.BUSY)a.feedback(source,"An inventory operation is being verified. Try again after confirmation.");
  else a.feedback(source,"Craft refused. Check profession rank, materials, repair reserves and free inventory space.");return 0;
 }
 private CorrectedGearCraftCommand(){}
}
