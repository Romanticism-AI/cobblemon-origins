package origins.workshop;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_7225;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Exact whole-inventory native CAS projection and closed commit boundary; no host registration. */
final class WorkshopNativeProjection {
    static final String LEGACY_STAGE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    static final String PHYSICAL_STAGE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    record Cell(String digest,int count,String key,Integer grade){}
    record Recipe(String key,List<String> ingredients,List<Integer> counts,boolean exact){}
    record Debit(int slot,String key,int grade,int count){}
    record Plan(UUID nonce,UUID owner,UUID world,UUID session,long revision,int selected,String recipe,int grade,
                String beforeSha,String afterSha,String beforeProgressSha,String afterProgressSha,List<Cell> before,List<Cell> after,List<Debit> debits,int outputSlot,String stage){
        Plan(UUID nonce,UUID owner,UUID world,UUID session,long revision,int selected,String recipe,int grade,String beforeSha,String afterSha,String beforeProgressSha,String afterProgressSha,List<Cell> before,List<Cell> after,List<Debit> debits,int outputSlot){this(nonce,owner,world,session,revision,selected,recipe,grade,beforeSha,afterSha,beforeProgressSha,afterProgressSha,before,after,debits,outputSlot,LEGACY_STAGE);}
        Plan { before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));debits=List.copyOf(debits); }
    }
    record SaveTicket(Plan plan,Thread serverThread){}
    interface Host {
        /** Independently authenticate and freeze the actual player, journal
         * STARTED plan, session/revision, station, native eligibility and
         * commercial issuer; exclude every inventory/progress/save writer. */
        boolean sealedStartedFrozen(class_3218 world,class_3222 player,Plan p);
        /** Must attach exact authoritative after-progress + nonce to same
         * native player save and schedule durable file readback off-thread.
         * Ticket is not proof of save or award. */
        SaveTicket beginSameFileSave(class_3218 world,class_3222 player,Plan p);
        void quarantine(class_3218 world,class_3222 player,Plan p);
    }
    private final Host host;
    private WorkshopNativeProjection(Host host){this.host=host;}
    static WorkshopNativeProjection explicitReview(boolean allowed,Host host){return new WorkshopNativeProjection(allowed?Objects.requireNonNull(host):null);}
    static final Map<String,Recipe> RECIPES=Map.of(
        "frostiron_brace",new Recipe("frostiron_brace",List.of("frostpine_timber","frostiron_ingot"),List.of(1,1),true),
        "stormfern_wrap",new Recipe("stormfern_wrap",List.of("stormfern_fiber"),List.of(2),false),
        "reedlock_poultice",new Recipe("reedlock_poultice",List.of("stormfern_wrap","stormfern_fiber"),List.of(1,1),false),
        "blackglass_rivet",new Recipe("blackglass_rivet",List.of("blackglass_copper"),List.of(2),false),
        "cistern_fitting",new Recipe("cistern_fitting",List.of("blackglass_rivet","blackglass_copper"),List.of(1,1),false));
    static final Map<String,String[]> OUTPUT=Map.of(
        "frostiron_brace",new String[]{"iron_ingot","423240","Frostiron Brace"},
        "stormfern_wrap",new String[]{"paper","423241","Stormfern Wrap"},
        "reedlock_poultice",new String[]{"paper","423242","Reedlock Poultice"},
        "blackglass_rivet",new String[]{"copper_ingot","423243","Blackglass Rivet"},
        "cistern_fitting",new String[]{"copper_ingot","423244","Cistern Fitting"});
    static boolean uuid(UUID v){return v!=null&&(v.getMostSignificantBits()!=0||v.getLeastSignificantBits()!=0);}
    static boolean hash(String v){return v!=null&&v.matches("[0-9a-f]{64}");}
    static String digest(String text){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(("origins/iceglass-native-unit/1\n"+text).getBytes(StandardCharsets.UTF_8)));}catch(Exception e){throw new IllegalStateException(e);}}
    static String outputText(String key,int q){var s=OUTPUT.get(key);if(s==null||q<1||q>3)throw new IllegalArgumentException("recipe output");return "{components:{\"minecraft:custom_data\":{origins_craft:{key:\""+key+"\",quality:"+q+"}},\"minecraft:custom_model_data\":"+s[1]+",\"minecraft:custom_name\":'\""+s[2]+" Q"+q+"\"'},count:1,id:\"minecraft:"+s[0]+"\"}";}
    static String commercialIngot(int q){return "{components:{\"minecraft:custom_data\":{origins_forge:{ingot:1b,quality:"+q+",realm:1}},\"minecraft:custom_model_data\":423214,\"minecraft:custom_name\":'\"Frostiron Ingot Q"+q+"\"'},count:1,id:\"minecraft:iron_ingot\"}";}
    private static boolean flag(class_2487 n,String k){return n.method_10573(k,1)&&n.method_10550(k)==1;}
    static Cell cell(class_1799 stack,class_7225.class_7874 reg){
        if(stack==null||reg==null)throw new IllegalArgumentException("native cell missing");if(stack.method_7960())return null;
        int count=stack.method_7947();if(count<1||count>64)throw new IllegalArgumentException("bad count");
        var ops=reg.method_57093(class_2509.field_11560);var nativeTag=class_1799.field_24671.encodeStart(ops,stack.method_46651(1)).getOrThrow();
        if(!(nativeTag instanceof class_2487 root))throw new IllegalArgumentException("native stack compound required");String text=root.toString();if(text.length()>131072)throw new IllegalArgumentException("oversized component evidence");String id=root.method_10558("id");
        var components=root.method_10562("components");int model=components.method_10550("minecraft:custom_model_data");var custom=components.method_10562("minecraft:custom_data");String key=null;Integer q=null;
        if(id.equals("minecraft:stick")&&model==423211&&custom.method_10573("stillwing",10)){
            var t=custom.method_10562("stillwing");if(flag(t,"timber")&&t.method_10573("quality",3)){key="frostpine_timber";q=t.method_10550("quality");}}
        if(id.equals("minecraft:iron_ingot")&&model==423214&&custom.method_10573("origins_forge",10)){
            var t=custom.method_10562("origins_forge");int g=t.method_10550("quality");if(flag(t,"ingot")&&t.method_10550("realm")==1&&t.method_10573("quality",3)&&g>=1&&g<=3&&text.equals(commercialIngot(g))){key="frostiron_ingot";q=g;}}
        if(custom.method_10573("origins_realm_harvest",10)){
            var t=custom.method_10562("origins_realm_harvest");if(flag(t,"gather")&&t.method_10573("quality",3)){
                if(id.equals("minecraft:string")&&model==423231&&t.method_10550("realm")==2){key="stormfern_fiber";q=t.method_10550("quality");}
                if(id.equals("minecraft:raw_copper")&&model==423233&&t.method_10550("realm")==3){key="blackglass_copper";q=t.method_10550("quality");}}}
        if(custom.method_10573("origins_craft",10)){
            var t=custom.method_10562("origins_craft");String k=t.method_10558("key");var spec=OUTPUT.get(k);
            if(spec!=null&&id.equals("minecraft:"+spec[0])&&model==Integer.parseInt(spec[1])&&t.method_10573("quality",3)){key=k;q=t.method_10550("quality");}}
        if(q!=null&&(q<1||q>3)){key=null;q=null;}
        return new Cell(digest(text),count,key,q);
    }
    static List<Cell> read(class_1799[] items,class_7225.class_7874 reg){
        if(items==null||items.length!=41)return null;try{var out=new ArrayList<Cell>(41);for(var item:items)out.add(cell(item,reg));return Collections.unmodifiableList(out);}catch(RuntimeException|LinkageError x){return null;}
    }
    static List<Debit> orderedDebits(Recipe r,List<Cell> before,int q){
        var out=new ArrayList<Debit>();for(int ingredient=0;ingredient<r.ingredients.size();ingredient++){
            String key=r.ingredients.get(ingredient);int remaining=r.counts.get(ingredient);
            for(int g=q;g<=(r.exact?q:3);g++)for(int slot=0;slot<41&&remaining>0;slot++){
                Cell c=before.get(slot);if(c!=null&&key.equals(c.key())&&Objects.equals(c.grade(),g)){int take=Math.min(remaining,c.count());remaining-=take;out.add(new Debit(slot,key,g,take));}}
            if(remaining!=0)return null;
        }return out;
    }
    static boolean valid(Plan p){return validBase(p)&&(LEGACY_STAGE.equals(p.stage)||PHYSICAL_STAGE.equals(p.stage));}
    static boolean validStage33(Plan p){return validBase(p)&&FinalPhysicalStageScope.GEOMETRY.equals(p.stage)&&Set.of("stormfern_wrap","reedlock_poultice","blackglass_rivet","cistern_fitting").contains(p.recipe);}
    private static boolean validBase(Plan p){return p!=null&&uuid(p.nonce)&&uuid(p.owner)&&uuid(p.world)&&uuid(p.session)&&p.revision>=0&&p.revision<Long.MAX_VALUE&&p.selected>=0&&p.selected<9&&p.grade>=1&&p.grade<=3&&RECIPES.containsKey(p.recipe)&&hash(p.beforeSha)&&hash(p.afterSha)&&hash(p.beforeProgressSha)&&hash(p.afterProgressSha)&&p.before.size()==41&&p.after.size()==41&&p.outputSlot>=0&&p.outputSlot<36;}
    static class_1799[] prepare(Plan p,class_1799[] original,class_7225.class_7874 reg){return valid(p)?prepareExact(p,original,reg):null;}
    static class_1799[] prepareStage33(Plan p,class_1799[] original,class_7225.class_7874 reg){return validStage33(p)?prepareExact(p,original,reg):null;}
    private static class_1799[] prepareExact(Plan p,class_1799[] original,class_7225.class_7874 reg){
        if(reg==null||!p.before.equals(read(original,reg)))return null;
        try{
            var expected=orderedDebits(RECIPES.get(p.recipe),p.before,p.grade);if(expected==null||!expected.equals(p.debits))return null;
            if(p.before.get(p.outputSlot)!=null)return null;int firstFree=-1;for(int i=0;i<36;i++)if(p.before.get(i)==null){firstFree=i;break;}if(firstFree!=p.outputSlot)return null;
            var next=new class_1799[41];for(int i=0;i<41;i++)next[i]=original[i].method_7972();
            for(var d:expected){int count=next[d.slot].method_7947()-d.count;next[d.slot]=count==0?class_1799.field_8037:next[d.slot].method_46651(count);}
            var ops=reg.method_57093(class_2509.field_11560);String text=outputText(p.recipe,p.grade);var result=class_1799.field_24671.parse(ops,class_2522.method_10718(text)).getOrThrow();
            if(!cell(result,reg).equals(new Cell(digest(text),1,p.recipe,p.grade)))return null;
            next[p.outputSlot]=result;return p.after.equals(read(next,reg))?next:null;
        }catch(RuntimeException|com.mojang.brigadier.exceptions.CommandSyntaxException|LinkageError malformed){return null;}
    }
    SaveTicket commit(class_3218 world,class_3222 player,Plan p){
        if(host==null||world==null||player==null||!valid(p))return null;boolean started=false;
        try{
            var server=world.method_8503();if(!server.method_18854()||!player.method_5667().equals(p.owner)||player.method_37908()!=world||server.method_3760().method_14602(p.owner)!=player||!host.sealedStartedFrozen(world,player,p))return null;
            var inventory=player.method_31548();if(inventory.field_7545!=p.selected)return null;var original=new class_1799[41];for(int i=0;i<41;i++)original[i]=inventory.method_5438(i).method_7972();
            var projected=prepare(p,original,world.method_30349());if(projected==null||!host.sealedStartedFrozen(world,player,p))return null;
            started=true;for(int i=0;i<41;i++)if(!class_1799.method_7973(original[i],projected[i]))inventory.method_5447(i,projected[i]);inventory.method_5431();
            var observed=new class_1799[41];for(int i=0;i<41;i++)observed[i]=inventory.method_5438(i);if(inventory.field_7545!=p.selected||!p.after.equals(read(observed,world.method_30349())))throw new IllegalStateException("native whole inventory projection mismatch");
            var ticket=host.beginSameFileSave(world,player,p);if(ticket==null||!p.equals(ticket.plan)||ticket.serverThread!=Thread.currentThread())throw new IllegalStateException("same-file inventory/progress save ticket missing");
            return ticket;
        }catch(RuntimeException|LinkageError problem){if(started)host.quarantine(world,player,p);return null;}
    }
}
