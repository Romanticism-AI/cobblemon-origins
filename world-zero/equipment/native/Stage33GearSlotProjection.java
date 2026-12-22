package origins.equipment;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_1738;
import net.minecraft.class_1819;
import net.minecraft.class_2487;
import net.minecraft.class_9334;

/** Exact detached equipment conservation: six physical slots and four persistent virtual ItemStacks.
 * No issuer, equip packet, registration, stat grant, or player-file writer. */
final class Stage33GearSlotProjection {
    static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
    static final String ATTACHMENT="origins:stage33_virtual_equipment_v1";
    enum Slot {
        HEAD("head",39), CHEST("chest",38), LEGS("legs",37), FEET("feet",36),
        NECKLACE("necklace",-1), RING_1("ring",-1), RING_2("ring",-1), RELIC("relic",-1),
        WEAPON("weapon",-2), SHIELD("shield",40);
        final String kind;final int index;
        Slot(String kind,int index){this.kind=kind;this.index=index;}
        boolean virtual(){return index==-1;}
        int physical(int selected){return index==-2?selected:index;}
    }
    private static final Set<String> FIELDS=Set.of("schema","owner","instance","item","slot","family","species","grade","custody_epoch");
    record Identity(UUID owner,UUID instance,String item,String kind,String family,String species,int grade,long epoch){}
    record Title(Identity identity,class_1799 issued,String affinitySha,String stage){}
    interface Authority { Title read(UUID owner,UUID instance); }
    record View(Slot slot,Identity identity,boolean eligible){}
    private record Location(int index,Slot virtualSlot){}
    private static boolean uuid(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
    private static boolean hash(String x){return x!=null&&x.matches("[a-f0-9]{64}")&&!x.equals("0".repeat(64));}
    private static class_1799 copy(class_1799 s){return s==null?null:s.method_7972();}
    private static boolean same(class_1799 a,class_1799 b){return a!=null&&b!=null&&class_1799.method_31577(a,b);}
    static final class Snapshot {
        private final UUID owner;private final int selected;private final class_1799[] inventory;
        private final EnumMap<Slot,class_1799> virtual;
        Snapshot(UUID owner,int selected,class_1799[] inventory,Map<Slot,class_1799> virtual){
            if(!uuid(owner)||selected<0||selected>8||inventory==null||inventory.length!=41||virtual==null)throw new IllegalArgumentException("incomplete player scope");
            this.owner=owner;this.selected=selected;this.inventory=Arrays.stream(inventory).map(Stage33GearSlotProjection::copy).toArray(class_1799[]::new);
            if(Arrays.asList(this.inventory).contains(null))throw new IllegalArgumentException("incomplete inventory");
            this.virtual=new EnumMap<>(Slot.class);
            for(var e:virtual.entrySet()){
                if(e.getKey()==null||!e.getKey().virtual()||e.getValue()==null||e.getValue().method_7960())throw new IllegalArgumentException("invalid virtual item");
                this.virtual.put(e.getKey(),copy(e.getValue()));
            }
        }
        UUID owner(){return owner;}
        int selected(){return selected;}
        class_1799 stack(int i){return copy(inventory[i]);}
        class_1799 slot(Slot s){return copy(raw(s));}
        Map<Slot,class_1799> virtual(){var m=new EnumMap<Slot,class_1799>(Slot.class);virtual.forEach((k,v)->m.put(k,copy(v)));return Collections.unmodifiableMap(m);}
        private class_1799 raw(Slot s){return s.virtual()?virtual.getOrDefault(s,class_1799.field_8037):inventory[s.physical(selected)];}
    }
    private static class_2487 custom(class_1799 s){
        if(s==null||s.method_7960())return null;var d=s.method_57824(class_9334.field_49628);return d==null?null:d.method_57461();
    }
    static boolean marked(class_1799 s){var n=custom(s);return n!=null&&(n.method_10541().contains("origins_equipment")||n.method_10541().contains("origins_basic_equipment"));}
    static Identity identity(class_1799 s){
        var d=custom(s);if(d==null||s.method_7947()!=1||s.method_7914()!=1)return null;
        if(d.method_10541().contains("origins_basic_equipment")){
            if(d.method_10541().contains("origins_equipment")||!d.method_10573("origins_basic_equipment",10))return null;
            return basicIdentity(d.method_10562("origins_basic_equipment"));
        }
        if(!d.method_10573("origins_equipment",10))return null;
        var m=d.method_10562("origins_equipment");
        if(!m.method_10541().equals(FIELDS)||!m.method_10573("schema",3)||m.method_10550("schema")!=2||
            !m.method_25928("owner")||!m.method_25928("instance")||!m.method_10573("grade",3)||!m.method_10573("custody_epoch",4))return null;
        for(var k:List.of("item","slot","family","species"))if(!m.method_10573(k,8))return null;
        var z=new Identity(m.method_25926("owner"),m.method_25926("instance"),m.method_10558("item"),m.method_10558("slot"),
            m.method_10558("family"),m.method_10558("species"),m.method_10550("grade"),m.method_10537("custody_epoch"));
        return uuid(z.owner)&&uuid(z.instance)&&z.item.matches("origins_signature:f[0-9]{3}/[a-z0-9_]{1,56}")&&
            z.family.matches("F00[1-9]|F0[1-8][0-9]|F090")&&z.item.startsWith("origins_signature:"+z.family.toLowerCase(Locale.ROOT)+"/")&&
            z.species.matches("cobblemon:[a-z0-9_]{1,48}")&&z.grade>=1&&z.grade<=3&&z.epoch>=1&&
            Arrays.stream(Slot.values()).anyMatch(k->k.kind.equals(z.kind))?z:null;
    }
    private static Identity basicIdentity(class_2487 m){
        if(!m.method_10541().equals(Set.of("schema","owner","instance","item","slot","grade","custody_epoch","required_level","tier","role_mask","quality_roll"))||
            !m.method_10573("schema",3)||m.method_10550("schema")!=1||!m.method_25928("owner")||!m.method_25928("instance")||
            !m.method_10573("item",8)||!m.method_10573("slot",8)||!m.method_10573("custody_epoch",4))return null;
        for(var k:List.of("grade","required_level","tier","role_mask","quality_roll"))if(!m.method_10573(k,3))return null;
        int tier=m.method_10550("tier"),grade=m.method_10550("grade"),mask=m.method_10550("role_mask"),quality=m.method_10550("quality_roll");
        if(tier<1||tier>3||grade<1||grade>3||mask<1||mask>31||m.method_10550("required_level")!=1+(tier-1)*3||
            !(grade==1&&quality>=70&&quality<=80||grade==2&&quality>=85&&quality<=92||grade==3&&quality>=96&&quality<=100))return null;
        var id=new Identity(m.method_25926("owner"),m.method_25926("instance"),m.method_10558("item"),m.method_10558("slot"),null,null,grade,m.method_10537("custody_epoch"));
        return uuid(id.owner)&&uuid(id.instance)&&!id.owner.equals(id.instance)&&id.epoch>=1&&id.item.matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")&&
            Arrays.stream(Slot.values()).anyMatch(e->e.kind.equals(id.kind))?id:null;
    }
    private static boolean fits(Slot slot,Identity id,class_1799 stack){
        if(!slot.kind.equals(id.kind))return false;
        var item=stack.method_7909();
        return switch(slot){
            case HEAD,CHEST,LEGS,FEET -> item instanceof class_1738 armor&&armor.method_7685().method_15434().equals(slot.kind);
            case SHIELD -> item instanceof class_1819;
            case NECKLACE,RING_1,RING_2,RELIC,WEAPON -> !(item instanceof class_1738)&&!(item instanceof class_1819);
        };
    }
    private static Map<UUID,Location> unique(Snapshot s){
        var seen=new HashMap<UUID,Location>();
        for(int i=0;i<41;i++){
            var stack=s.inventory[i];if(!marked(stack))continue;var id=identity(stack);
            if(id==null||!s.owner.equals(id.owner)||seen.putIfAbsent(id.instance,new Location(i,null))!=null)return null;
        }
        for(var e:s.virtual.entrySet()){
            var id=identity(e.getValue());
            if(id==null||!s.owner.equals(id.owner)||!fits(e.getKey(),id,e.getValue())||
                seen.putIfAbsent(id.instance,new Location(-1,e.getKey()))!=null)return null;
        }
        return seen;
    }
    private static Title custody(Snapshot s,Slot slot,class_1799 stack,Authority authority,String stage){
        var id=identity(stack);if(id==null||authority==null||!s.owner.equals(id.owner)||!fits(slot,id,stack))return null;
        var first=authority.read(id.owner,id.instance);if(!matches(first,id,stack,stage))return null;
        var second=authority.read(id.owner,id.instance);
        return matches(second,id,stack,stage)&&Objects.equals(first.affinitySha,second.affinitySha)?second:null;
    }
    private static boolean matches(Title t,Identity id,class_1799 stack,String stage){
        return t!=null&&id.equals(t.identity)&&stage.equals(t.stage)&&(t.affinitySha==null||hash(t.affinitySha))&&id.equals(identity(t.issued))&&same(t.issued,stack);
    }
    static List<View> view(Snapshot s,Authority authority){return viewAt(s,authority,STAGE);}
    /** Distinct corrected title authority; a legacy Stage33 title is not a corrected-stage title. */
    static List<View> viewCorrected(Snapshot s,Authority authority){return viewAt(s,authority,CorrectedGearScope.STAGE);}
    private static List<View> viewAt(Snapshot s,Authority authority,String stage){
        if(s==null||unique(s)==null)return null;var out=new ArrayList<View>();
        for(var slot:Slot.values()){
            var stack=s.raw(slot);if(stack.method_7960()||!marked(stack))continue;
            var id=identity(stack);if(id==null)return null;
            if((slot==Slot.WEAPON||slot==Slot.SHIELD)&&!slot.kind.equals(id.kind))continue;
            var t=custody(s,slot,stack,authority,stage);if(t==null)return null;out.add(new View(slot,t.identity,hash(t.affinitySha)));
        }
        return List.copyOf(out);
    }
    /** Moves one physical item; never substitutes an occupied gear cell or bag cell. */
    static Snapshot move(Snapshot s,Slot slot,int bagIndex,boolean equip,Authority authority){return moveAt(s,slot,bagIndex,equip,authority,STAGE);}
    static Snapshot moveCorrected(Snapshot s,Slot slot,int bagIndex,boolean equip,Authority authority){return moveAt(s,slot,bagIndex,equip,authority,CorrectedGearScope.STAGE);}
    private static Snapshot moveAt(Snapshot s,Slot slot,int bagIndex,boolean equip,Authority authority,String stage){
        if(s==null||slot==null||bagIndex<0||bagIndex>=36||viewAt(s,authority,stage)==null)return null;
        if(!slot.virtual()&&slot.physical(s.selected)==bagIndex)return null;
        var source=equip?s.inventory[bagIndex]:s.raw(slot);
        var dest=equip?s.raw(slot):s.inventory[bagIndex];
        if(source.method_7960()||!dest.method_7960())return null;
        var title=custody(s,slot,source,authority,stage);
        if(title==null||equip&&!hash(title.affinitySha))return null;
        var before=unique(s);var id=identity(source);
        if(before==null||id==null||!before.containsKey(id.instance))return null;
        var cells=s.inventory.clone();var virtual=new EnumMap<>(s.virtual);
        cells[bagIndex]=equip?class_1799.field_8037:source;
        if(slot.virtual()){if(equip)virtual.put(slot,source);else virtual.remove(slot);}
        else cells[slot.physical(s.selected)]=equip?source:class_1799.field_8037;
        var next=new Snapshot(s.owner,s.selected,cells,virtual);
        var after=unique(next);
        if(after==null||!before.keySet().equals(after.keySet())||viewAt(next,authority,stage)==null)return null;
        for(var serial:before.keySet())if(!serial.equals(id.instance)&&!before.get(serial).equals(after.get(serial)))return null;
        return next;
    }
    static final Codec<Map<String,class_1799>> VIRTUAL_CODEC=Codec.unboundedMap(Codec.STRING,class_1799.field_24671)
        .validate(m->{
            var seen=new HashSet<UUID>();UUID owner=null;
            for(var e:m.entrySet()){
                Slot slot;try{slot=Slot.valueOf(e.getKey());}catch(IllegalArgumentException fail){return DataResult.error(()->"invalid equipment key");}
                var id=identity(e.getValue());
                if(!slot.virtual()||id==null||!fits(slot,id,e.getValue())||!seen.add(id.instance))return DataResult.error(()->"invalid virtual stack");
                if(owner!=null&&!owner.equals(id.owner))return DataResult.error(()->"cross-owner virtual stack");
                owner=id.owner;
            }
            return DataResult.success(m);
        });
    static boolean mounted(){return false;}
    private Stage33GearSlotProjection(){}
}
