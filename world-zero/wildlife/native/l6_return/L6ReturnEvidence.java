package origins.nativeproof.l6return;

import java.util.*;

/** A bounded memory witness, not a signed receipt or gameplay grant. */
final class L6ReturnEvidence {
    record Point(int x,int y,int z,String support) {}
    enum Site {
        // The second point is a native geometry witness only, not approval
        // of a guardian at a position labeled candidate in old terrain.
        MORAINE("moraine",1,1,3,new Point(-1785,81,-1110,"andesite"),new Point(-1786,81,-1110,"tuff")),
        REEDGLASS("reedglass",2,2,3,new Point(1503,69,681,"polished_tuff"),new Point(1509,69,672,"stone_bricks")),
        CINDERLINE("cinderline",3,3,3,new Point(-1788,99,1269,"tuff"),new Point(-1789,99,1269,"basalt")),
        ICEGLASS("iceglass",1,4,6,new Point(-1445,122,-1919,"cyan_terracotta"),new Point(-1446,122,-1919,"andesite")),
        FULGAR("fulgar",2,5,6,new Point(2425,113,238,"tuff_bricks"),new Point(2426,113,227,"tuff_bricks")),
        BLACKGLASS("blackglass",3,6,6,new Point(-1175,101,2071,"tuff"),new Point(-1175,101,2072,"blackstone"));
        final String name;
        final int realm,id,minimumLevel;
        final Point exit,witness;
        Site(String name,int realm,int id,int minimumLevel,Point exit,Point witness){
            this.name=name;this.realm=realm;this.id=id;this.minimumLevel=minimumLevel;this.exit=exit;this.witness=witness;
        }
    }
    record Victory(Site site,UUID deployment,String run,UUID nativeBattle,UUID originalGuardian,UUID originalPokemon,
                   List<UUID> roleOwners,int ticket,int group,long verifiedAt,long expiresAt) {
        Victory {
            roleOwners=List.copyOf(roleOwners);
            if (site==null||!valid(deployment)||run==null||!run.matches("[0-9a-f]{32}")||!valid(nativeBattle)
                ||!valid(originalGuardian)||!valid(originalPokemon)||nativeBattle.equals(originalGuardian)
                ||nativeBattle.equals(originalPokemon)||originalGuardian.equals(originalPokemon)
                ||roleOwners.isEmpty()||roleOwners.size()>2||(site==Site.REEDGLASS&&roleOwners.size()!=1)||roleOwners.stream().anyMatch(p->!valid(p))
                ||new HashSet<>(roleOwners).size()!=roleOwners.size()||ticket<1||group<1
                ||verifiedAt<0||expiresAt<=verifiedAt||expiresAt-verifiedAt>12000)
                throw new IllegalArgumentException("invalid exact dungeon native victory scope");
        }
        static boolean valid(UUID p){return p!=null&&(p.getMostSignificantBits()!=0||p.getLeastSignificantBits()!=0);}
        boolean during(long tick){return verifiedAt<=tick&&tick<expiresAt;}
    }
    record NativeSession(Object player,Object listener,Object channel,Object world,int recordedDeathCount) {
        boolean distinct(NativeSession other){
            return other==null || (player!=other.player && listener!=other.listener && channel!=other.channel);
        }
        boolean same(NativeSession other){
            return other!=null&&player!=null&&listener!=null&&channel!=null&&world!=null
                &&player==other.player&&listener==other.listener&&channel==other.channel
                &&world==other.world&&recordedDeathCount>=0&&recordedDeathCount==other.recordedDeathCount;
        }
    }
    record Tick(Victory authority,UUID owner,int role,long savedTick,NativeSession confirmedAtVictory,
                NativeSession live,boolean authorizedSeat,int observedExitStamp,boolean grounded,Point exactDryExit) {}
    record Observation(Victory victory,UUID owner,int role,long observedAt,Point exit) {}
    private static final class Lane {
        NativeSession original;
        long armedAt=-1,lastTick=-1;
        boolean revoked;
        Observation result;
    }
    private final Victory expected;
    private final List<Lane> lanes;
    private boolean retired;
    L6ReturnEvidence(Victory expected){
        this.expected=Objects.requireNonNull(expected);
        lanes=expected.roleOwners.stream().map(p->new Lane()).toList();
    }
    void revoke(UUID owner){
        int role=expected.roleOwners.indexOf(owner);
        if(role>=0&&lanes.get(role).result==null){
            var p=lanes.get(role);p.revoked=true;p.original=null;
        }
    }
    Optional<Observation> observe(Tick t){
        if(retired||t==null||t.owner==null)return Optional.empty();
        int i=expected.roleOwners.indexOf(t.owner);
        if(i<0)return Optional.empty();
        var p=lanes.get(i);
        if(p.revoked||p.result!=null)return Optional.empty();
        if(t.savedTick<p.lastTick){revoke(t.owner);return Optional.empty();}
        if(t.savedTick==p.lastTick)return Optional.empty();
        p.lastTick=t.savedTick;
        if(!expected.equals(t.authority)||!expected.during(t.savedTick)||!t.authorizedSeat||i+1!=t.role
                ||t.confirmedAtVictory==null||!t.confirmedAtVictory.same(t.live)){
            revoke(t.owner);return Optional.empty();
        }
        if(p.original==null){
            // The existing room controller's stamp must become visible
            // after a same-session verified battle, never be adopted.
            if(t.savedTick-expected.verifiedAt>1 || t.observedExitStamp==expected.ticket){
                revoke(t.owner);return Optional.empty();
            }
            for(var other:lanes)if (other!=p&&!t.live.distinct(other.original)){
                revoke(t.owner);return Optional.empty();
            }
            p.original=t.live;
            p.armedAt=t.savedTick;
            return Optional.empty();
        }
        if(!p.original.same(t.live)){revoke(t.owner);return Optional.empty();}
        if(t.savedTick>p.armedAt&&t.observedExitStamp==expected.ticket&&t.grounded&&expected.site.exit.equals(t.exactDryExit)){
            p.result=new Observation(expected,t.owner,t.role,t.savedTick,t.exactDryExit);
            // Retain the two original sessions only until retirement,
            // so a later role cannot re-use an already witnessed session.
            return Optional.of(p.result);
        }
        return Optional.empty();
    }
    List<Observation> read(){
        return retired?List.of():lanes.stream().map(p->p.result).filter(Objects::nonNull).toList();
    }
    void retire(){retired=true;for(var p:lanes){p.original=null;p.result=null;p.revoked=true;}}
}
