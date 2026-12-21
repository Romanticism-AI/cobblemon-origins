package origins.huntxp;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.List;
import java.util.UUID;

/** Canonical curve and immutable same-player saved XP projection. */
record HuntXpPersistentProfile(UUID owner,UUID world,UUID nonce,UUID battle,UUID specimen,UUID session,UUID encounter,
    String family,int cohortLevel,String geometry,String stage,int realm,int role,int xp,int level,int points,List<Integer> talents,
    int milestones,long revision,int previousXp,int previousLevel,int previousPoints,String outcome) {
    HuntXpPersistentProfile{if(talents!=null)talents=List.copyOf(talents);}
    static final String GEOMETRY="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    static final String STAGE="94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260";
    static final String WORKSHOP_STAGE="e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913";
    static final int[] CURVE={0,1,3,6,10,15,21,28,36,45};
    static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    static int level(int n){for(int i=CURVE.length-1;i>=0;i--)if(n>=CURVE[i])return i+1;return 0;}
    private static final Codec<UUID> UUID_CODEC=Codec.STRING.comapFlatMap(v->{
        try{var u=UUID.fromString(v);return id(u)&&u.toString().equals(v)?DataResult.success(u):DataResult.error(()->"invalid UUID");}
        catch(IllegalArgumentException e){return DataResult.error(()->"invalid UUID");}
    },UUID::toString);
    // Split the record into two codec groups to retain validation below the
    // DFU group arity limit.
    record Identity(UUID owner,UUID world,UUID nonce,UUID battle,UUID specimen,UUID session,UUID encounter,String family,int cohortLevel,String geometry,String stage){}
    record Progress(int realm,int role,int xp,int level,int points,List<Integer> talents,int milestones,long revision,
                    int previousXp,int previousLevel,int previousPoints,String outcome){}
    static final Codec<Identity> IDENTITY=RecordCodecBuilder.create(x->x.group(
        UUID_CODEC.fieldOf("owner").forGetter(Identity::owner),UUID_CODEC.fieldOf("world").forGetter(Identity::world),
        UUID_CODEC.fieldOf("nonce").forGetter(Identity::nonce),UUID_CODEC.fieldOf("battle").forGetter(Identity::battle),
        UUID_CODEC.fieldOf("specimen").forGetter(Identity::specimen),UUID_CODEC.fieldOf("session").forGetter(Identity::session),
        UUID_CODEC.fieldOf("encounter").forGetter(Identity::encounter),Codec.STRING.fieldOf("family").forGetter(Identity::family),
        Codec.INT.fieldOf("cohort_level").forGetter(Identity::cohortLevel),Codec.STRING.fieldOf("geometry").forGetter(Identity::geometry),Codec.STRING.fieldOf("stage").forGetter(Identity::stage)
    ).apply(x,Identity::new));
    static final Codec<Progress> PROGRESS=RecordCodecBuilder.create(x->x.group(
        Codec.INT.fieldOf("realm").forGetter(Progress::realm),Codec.INT.fieldOf("role").forGetter(Progress::role),
        Codec.INT.fieldOf("xp").forGetter(Progress::xp),Codec.INT.fieldOf("level").forGetter(Progress::level),
        Codec.INT.fieldOf("points").forGetter(Progress::points),Codec.INT.listOf().fieldOf("talents").forGetter(Progress::talents),
        Codec.INT.fieldOf("milestones").forGetter(Progress::milestones),Codec.LONG.fieldOf("revision").forGetter(Progress::revision),
        Codec.INT.fieldOf("previous_xp").forGetter(Progress::previousXp),Codec.INT.fieldOf("previous_level").forGetter(Progress::previousLevel),
        Codec.INT.fieldOf("previous_points").forGetter(Progress::previousPoints),Codec.STRING.fieldOf("outcome").forGetter(Progress::outcome)
    ).apply(x,Progress::new));
    static final Codec<HuntXpPersistentProfile> CODEC=RecordCodecBuilder.<HuntXpPersistentProfile>create(x->x.group(
        IDENTITY.fieldOf("identity").forGetter(p->new Identity(p.owner,p.world,p.nonce,p.battle,p.specimen,p.session,p.encounter,p.family,p.cohortLevel,p.geometry,p.stage)),
        PROGRESS.fieldOf("progress").forGetter(p->new Progress(p.realm,p.role,p.xp,p.level,p.points,p.talents,p.milestones,p.revision,p.previousXp,p.previousLevel,p.previousPoints,p.outcome))
    ).apply(x,(i,p)->new HuntXpPersistentProfile(i.owner,i.world,i.nonce,i.battle,i.specimen,i.session,i.encounter,i.family,i.cohortLevel,i.geometry,i.stage,p.realm,p.role,p.xp,p.level,p.points,
        p.talents,p.milestones,p.revision,p.previousXp,p.previousLevel,p.previousPoints,p.outcome))).validate(p->p.valid()?DataResult.success(p):DataResult.error(()->"invalid native hunt XP projection"));
    boolean valid(){
        if(!id(owner)||!id(world)||!id(nonce)||!id(battle)||!id(specimen)||!id(session)||!id(encounter)||new java.util.HashSet<>(List.of(owner,world,nonce,battle,specimen,session,encounter)).size()!=7
            ||family==null||!family.matches("F[0-9]{3}")||Integer.parseInt(family.substring(1))<1||Integer.parseInt(family.substring(1))>90||cohortLevel<1||cohortLevel>10
            ||!GEOMETRY.equals(geometry)||!(STAGE.equals(stage)||WORKSHOP_STAGE.equals(stage))||realm<1||realm>3||role<1||role>6||xp<3||xp>45||previousXp<3||previousXp>45
            ||level!=level(xp)||previousLevel!=level(previousXp)||revision<=0||talents==null||talents.size()!=4||milestones<0||milestones>3
            ||level>=4&&milestones<1||level>=7&&milestones<2||milestones==3&&level<10||previousLevel>=4&&milestones<1||previousLevel>=7&&milestones<2
            ||points<0||previousPoints<0||points>level-1||previousPoints>previousLevel-1||outcome==null)return false;
        int count=0;int[] unlock={2,4,7,10};
        for(int i=0;i<4;i++){Integer t=talents.get(i);if(t==null||t<0||t>2||t!=0&&previousLevel<unlock[i])return false;if(t!=0)count++;}
        if(points+count!=level-1||previousPoints+count!=previousLevel-1)return false;
        return switch(outcome){
            case "EARNED"->previousXp<45&&Math.abs(cohortLevel-previousLevel)<=1&&xp==previousXp+1&&points==previousPoints+(level>previousLevel?1:0)
                &&!(previousLevel==3&&level==4&&milestones<1)&&!(previousLevel==6&&level==7&&milestones<2);
            case "LEVEL_CAP"->previousXp==45&&xp==previousXp&&points==previousPoints;
            case "LEVEL_RANGE"->previousXp<45&&Math.abs(cohortLevel-previousLevel)>1&&xp==previousXp&&points==previousPoints;
            case "MILESTONE_REQUIRED"->Math.abs(cohortLevel-previousLevel)<=1&&xp==previousXp&&points==previousPoints&&
                (previousLevel==3&&xp==5&&milestones==0||previousLevel==6&&xp==20&&milestones==1);
            default -> false;
        };
    }
}
