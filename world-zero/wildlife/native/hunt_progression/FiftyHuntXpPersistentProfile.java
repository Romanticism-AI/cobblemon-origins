package origins.huntxp;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.List;
import java.util.UUID;

/** Independent stage33 marker, never accepted as old stage31/32 profile. */
record FiftyHuntXpPersistentProfile(UUID owner,UUID world,UUID deployment,UUID session,String claim,String terminal,String slot,long generation,
    String geometry,String stage,String packset,String policy,int realm,int role,int xp,int level,int points,List<Integer> talents,int milestones,long revision,
    int previousXp,int previousLevel,int previousPoints,String outcome) {
    static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
    static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
    static final String PACKSET="8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873";
    static final String SELECTED_PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
    static final String SELECTED_PAIR="ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1",SELECTED_SOLO="cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09";
    static final String POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296";
    FiftyHuntXpPersistentProfile{if(talents!=null)talents=List.copyOf(talents);}
    static final java.util.Map<String,Integer> SITES=java.util.Map.ofEntries(
        java.util.Map.entry("rushwater-flats/bed-01",202),
        java.util.Map.entry("frostpine-hollow/bed-01",103),
        java.util.Map.entry("ember-scrape/bed-01",302),
        java.util.Map.entry("split-ice-wash/bed-01",106),
        java.util.Map.entry("reedlock-fen-floodgate/bed-01",203),
        java.util.Map.entry("east-hollow-calcite/bed-01",101),
        java.util.Map.entry("frostpine-echo-ledge/bed-01",102),
        java.util.Map.entry("hangingwater-dry-receiver/bed-01",104),
        java.util.Map.entry("leegrass-moss-seam/bed-01",202),
        java.util.Map.entry("splitweir-silt-verge/bed-01",301),
        java.util.Map.entry("quarry-warm-lee/bed-01",304),
        java.util.Map.entry("kilnward-rise/bed-01",309),
        java.util.Map.entry("whiteout-frozen-seep/bed-01",108),
        java.util.Map.entry("fulgar-training-terrace/bed-01",205),
        java.util.Map.entry("frostwillow-run-geodude/bed-01",101),
        java.util.Map.entry("frostwillow-run-igglybuff/bed-01",101),
        java.util.Map.entry("frostwillow-run-pidgey/bed-01",102),
        java.util.Map.entry("frostwillow-run-rattata/bed-01",102),
        java.util.Map.entry("emberthorn-wash-geodude/bed-01",301),
        java.util.Map.entry("emberthorn-wash-igglybuff/bed-01",301),
        java.util.Map.entry("emberthorn-wash-pidgey/bed-01",302),
        java.util.Map.entry("emberthorn-wash-rattata/bed-01",302),
        java.util.Map.entry("reedwind-meadows-geodude/bed-01",201),
        java.util.Map.entry("reedwind-meadows-igglybuff/bed-01",201),
        java.util.Map.entry("reedwind-meadows-pidgey/bed-01",202),
        java.util.Map.entry("reedwind-meadows-rattata/bed-01",202),
        java.util.Map.entry("hangingwater-rimewood-abra/bed-01",104),
        java.util.Map.entry("hangingwater-rimewood-togepi/bed-01",104),
        java.util.Map.entry("hangingwater-rimewood-snom/bed-01",105),
        java.util.Map.entry("hangingwater-rimewood-rufflet/bed-01",106),
        java.util.Map.entry("blackglass-cinderwood-ekans/bed-01",304),
        java.util.Map.entry("blackglass-cinderwood-cyndaquil/bed-01",305),
        java.util.Map.entry("blackglass-cinderwood-nacli/bed-01",305),
        java.util.Map.entry("blackglass-cinderwood-growlithe/bed-01",306),
        java.util.Map.entry("gale-reed-commons-budew/bed-01",204),
        java.util.Map.entry("gale-reed-commons-oddish/bed-01",204),
        java.util.Map.entry("gale-reed-commons-mareep/bed-01",205),
        java.util.Map.entry("gale-reed-commons-riolu/bed-01",206),
        java.util.Map.entry("ashen-crown-shoulders-rhyhorn/bed-01",309),
        java.util.Map.entry("calcite-breach-snorunt/bed-01",109),
        java.util.Map.entry("calcite-breach-ralts/bed-01",108),
        java.util.Map.entry("embercrust-ravines-gible/bed-01",307),
        java.util.Map.entry("embercrust-ravines-houndour/bed-01",307),
        java.util.Map.entry("embercrust-ravines-larvitar/bed-01",308),
        java.util.Map.entry("galespine-high-pasture-shinx/bed-01",207),
        java.util.Map.entry("galespine-high-pasture-scyther/bed-01",208),
        java.util.Map.entry("galespine-high-pasture-croagunk/bed-01",208),
        java.util.Map.entry("needlewind-tarns-sneasel/bed-01",107),
        java.util.Map.entry("needlewind-tarns-zorua/bed-01",108),
        java.util.Map.entry("thunderhead-scree-rookidee/bed-01",209)
    );
    static final java.util.Map<String,Integer> DUNGEONS=java.util.Map.of("dungeon/moraine",103,"dungeon/iceglass",106,"dungeon/whiteout",110,"dungeon/reedglass",203,"dungeon/fulgar",206,"dungeon/thunderhead",210,"dungeon/cinderline",303,"dungeon/blackglass",306,"dungeon/ashencrown",310);
    boolean dungeonReward(){return "DUNGEON_REWARD".equals(outcome);}
    boolean migration(){return "SCOPE_MIGRATION".equals(outcome);}
    boolean selected(){return SELECTED_PACKSET.equals(packset)&&hex(geometry)&&hex(stage)&&POLICY.equals(policy);}
    boolean historic(){return GEOMETRY.equals(geometry)&&STAGE.equals(stage)&&PACKSET.equals(packset)&&POLICY.equals(policy);}
    static boolean hex(String s){return s!=null&&s.matches("[0-9a-f]{64}")&&!s.equals("0".repeat(64));}
    private static final Codec<UUID> U=Codec.STRING.comapFlatMap(v->{try{var u=UUID.fromString(v);return HuntXpPersistentProfile.id(u)&&u.toString().equals(v)?DataResult.success(u):DataResult.error(()->"invalid UUID");}catch(IllegalArgumentException e){return DataResult.error(()->"invalid UUID");}},UUID::toString);
    record I(UUID owner,UUID world,UUID deployment,UUID session,String claim,String terminal,String slot,long generation,String geometry,String stage,String packset,String policy){}
    record P(int realm,int role,int xp,int level,int points,List<Integer> talents,int milestones,long revision,int previousXp,int previousLevel,int previousPoints,String outcome){}
    static final Codec<I> IC=RecordCodecBuilder.create(x->x.group(U.fieldOf("owner").forGetter(I::owner),U.fieldOf("world").forGetter(I::world),U.fieldOf("deployment").forGetter(I::deployment),U.fieldOf("session").forGetter(I::session),Codec.STRING.fieldOf("claim").forGetter(I::claim),Codec.STRING.fieldOf("terminal").forGetter(I::terminal),Codec.STRING.fieldOf("slot").forGetter(I::slot),Codec.LONG.fieldOf("generation").forGetter(I::generation),Codec.STRING.fieldOf("geometry").forGetter(I::geometry),Codec.STRING.fieldOf("stage").forGetter(I::stage),Codec.STRING.fieldOf("packset").forGetter(I::packset),Codec.STRING.fieldOf("policy").forGetter(I::policy)).apply(x,I::new));
    static final Codec<P> PC=RecordCodecBuilder.create(x->x.group(Codec.INT.fieldOf("realm").forGetter(P::realm),Codec.INT.fieldOf("role").forGetter(P::role),Codec.INT.fieldOf("xp").forGetter(P::xp),Codec.INT.fieldOf("level").forGetter(P::level),Codec.INT.fieldOf("points").forGetter(P::points),Codec.INT.listOf().fieldOf("talents").forGetter(P::talents),Codec.INT.fieldOf("milestones").forGetter(P::milestones),Codec.LONG.fieldOf("revision").forGetter(P::revision),Codec.INT.fieldOf("previous_xp").forGetter(P::previousXp),Codec.INT.fieldOf("previous_level").forGetter(P::previousLevel),Codec.INT.fieldOf("previous_points").forGetter(P::previousPoints),Codec.STRING.fieldOf("outcome").forGetter(P::outcome)).apply(x,P::new));
    static final Codec<FiftyHuntXpPersistentProfile> CODEC=RecordCodecBuilder.<FiftyHuntXpPersistentProfile>create(x->x.group(IC.fieldOf("identity").forGetter(p->new I(p.owner,p.world,p.deployment,p.session,p.claim,p.terminal,p.slot,p.generation,p.geometry,p.stage,p.packset,p.policy)),PC.fieldOf("progress").forGetter(p->new P(p.realm,p.role,p.xp,p.level,p.points,p.talents,p.milestones,p.revision,p.previousXp,p.previousLevel,p.previousPoints,p.outcome))).apply(x,(i,p)->new FiftyHuntXpPersistentProfile(i.owner,i.world,i.deployment,i.session,i.claim,i.terminal,i.slot,i.generation,i.geometry,i.stage,i.packset,i.policy,p.realm,p.role,p.xp,p.level,p.points,p.talents,p.milestones,p.revision,p.previousXp,p.previousLevel,p.previousPoints,p.outcome))).validate(p->p.valid()?DataResult.success(p):DataResult.error(()->"invalid independent fifty profile"));
    boolean valid(){
        if(!HuntXpPersistentProfile.id(owner)||!HuntXpPersistentProfile.id(world)||!HuntXpPersistentProfile.id(deployment)||!HuntXpPersistentProfile.id(session)||new java.util.HashSet<>(List.of(owner,world,deployment,session)).size()!=4||!hex(claim)||!hex(terminal)||claim.equals(terminal)||slot==null||!(slot.matches("[A-Za-z0-9_-]{1,90}/bed-01")||DUNGEONS.containsKey(slot)||"migration/selected-scope".equals(slot))||generation<1||!(historic()||selected())||realm<1||realm>3||role<1||role>6||xp<3||xp>45||previousXp<3||previousXp>45||level!=HuntXpPersistentProfile.level(xp)||previousLevel!=HuntXpPersistentProfile.level(previousXp)||revision<1||talents==null||talents.size()!=4||milestones<0||milestones>3||level>=4&&milestones<1||level>=7&&milestones<2||milestones==3&&level<10||previousLevel>=4&&milestones<1||previousLevel>=7&&milestones<2||points<0||previousPoints<0||outcome==null)return false;
        int count=0;int[] unlock={2,4,7,10};for(int i=0;i<4;i++){Integer t=talents.get(i);if(t==null||t<0||t>2||t!=0&&previousLevel<unlock[i])return false;if(t!=0)count++;}
        if(points+count!=level-1||previousPoints+count!=previousLevel-1)return false;
        if(migration())return selected()&&"migration/selected-scope".equals(slot)&&generation==1&&xp==previousXp&&level==previousLevel&&points==previousPoints;
        if(dungeonReward()){
            Integer d=DUNGEONS.get(slot);if(d==null||generation!=1||d/100!=realm)return false;
            int floor=d%100,earned=floor==3?1:floor==6?2:3;
            return previousLevel>=floor&&milestones>=earned&&xp==Math.min(45,previousXp+(floor==3?1:floor==6?2:0))
                &&points==previousPoints+level-previousLevel;
        }
        Integer site=(selected()?SelectedOrdinarySiteLevels.SITES:SITES).get(slot);if(site==null||site/100!=realm)return false;int cohort=site%100;
        String reason=previousLevel==10?"LEVEL_CAP":Math.abs(cohort-previousLevel)>1?"LEVEL_RANGE":cohort>=7&&milestones<2||cohort>=4&&milestones<1?"REGIONAL_MILESTONE_REQUIRED":(previousLevel==3&&previousXp==5&&milestones==0||previousLevel==6&&previousXp==20&&milestones==1)?"MILESTONE_REQUIRED":"EARNED";
        if(!outcome.equals(reason))return false;
        return switch(outcome){case "EARNED"->previousXp<45&&xp==previousXp+1&&points==previousPoints+(level>previousLevel?1:0)&&!(previousLevel==3&&level==4&&milestones<1)&&!(previousLevel==6&&level==7&&milestones<2);
        case "LEVEL_CAP"->previousXp==45&&xp==previousXp&&points==previousPoints;
        case "LEVEL_RANGE","REGIONAL_MILESTONE_REQUIRED","MILESTONE_REQUIRED"->previousXp<45&&xp==previousXp&&points==previousPoints;
        default -> false;};
    }
}
