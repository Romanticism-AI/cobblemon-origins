package origins.partybond.root;

import static origins.partybond.root.RootBondPolicy.PlayerClass;

/** Canonical legacy durable ledger only. Nine earned points at L10, four reviewed historical A/B slots. */
final class EarnedTalentLedger {
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45},TIERS={2,4,7,10};
    enum Practice {
        BRACED_GUARD,READY_GUARD,SHORTSTEP,LONGSTEP,PIERCING_AIM,MEASURED_RECOVERY,LONG_FOCUS,CONDENSED_PULSE,SHELTER_AFTERCARE,STEADY_HANDS
    }
    record Profile(PlayerClass role,int level,int xp,int points,int tierBits){
        int branch(int tier){for(int i=0;i<TIERS.length;i++)if(TIERS[i]==tier)return (tierBits>>(2*(TIERS.length-1-i)))&3;return 0;}
        int spent(){int n=0;for(int tier:TIERS)if(branch(tier)>0)n++;return n;}
        Practice exactPrivatePractice(){return switch(role){
            case WARRIOR -> branch(2)==1?Practice.BRACED_GUARD:branch(2)==2?Practice.READY_GUARD:null;
            case ROGUE -> branch(4)==1?Practice.SHORTSTEP:branch(4)==2?Practice.LONGSTEP:null;
            case HUNTER -> branch(2)==1?Practice.PIERCING_AIM:branch(2)==2?Practice.MEASURED_RECOVERY:null;
            case MAGE -> branch(2)==1?Practice.LONG_FOCUS:branch(2)==2?Practice.CONDENSED_PULSE:null;
            case PRIEST -> branch(4)==1?Practice.SHELTER_AFTERCARE:branch(4)==2?Practice.STEADY_HANDS:null;
        };}
    }
    private EarnedTalentLedger(){}
    static Profile exact(int roleScore,int level,int xp,int points,int... branches){
        var role=PlayerClass.forCanonicalScore(roleScore);
        if(role==null||level<1||level>10||xp<XP[level-1]||xp>(level==10?45:XP[level]-1)
            ||points<0||points>9||branches==null||branches.length!=TIERS.length)return null;
        int spent=0,bits=0;
        for(int i=0;i<TIERS.length;i++){
            int v=branches[i];if(v<0||v>2||v!=0&&level<TIERS[i])return null;
            if(v!=0)spent++;bits=(bits<<2)|v;
        }
        return points+spent==level-1?new Profile(role,level,xp,points,bits):null;
    }
}
