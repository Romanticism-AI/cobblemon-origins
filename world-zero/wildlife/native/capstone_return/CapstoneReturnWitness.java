package origins.nativeproof.capstonereturn;

import java.util.*;

/** Exact two-capstone spatial observation candidate; no proof import or reward. */
final class CapstoneReturnWitness {
    record Pad(int x,int y,int z,String floor) {}
    enum Route {
        WHITEOUT("whiteout",1,7,List.of(
            new Pad(-605,162,-2253,"polished_andesite"),new Pad(-605,162,-2243,"polished_andesite"),
            new Pad(-639,156,-2246,"andesite"),new Pad(-675,156,-2325,"andesite"),
            new Pad(-675,156,-2326,"andesite"),new Pad(-675,156,-2327,"polished_tuff"))),
        THUNDERHEAD("thunderhead",2,8,List.of(
            new Pad(1918,138,-905,"polished_tuff"),new Pad(1935,138,-899,"polished_tuff"),
            new Pad(1956,137,-918,"polished_tuff"),new Pad(1962,137,-918,"polished_andesite"),
            new Pad(1963,137,-918,"tuff"))),
        ASHENCROWN("ashencrown",3,9,List.of(
            new Pad(195,161,2141,"smooth_basalt"),new Pad(195,163,2175,"tuff"),
            new Pad(171,164,2173,"tuff"),new Pad(147,164,2174,"tuff"),
            new Pad(126,164,2170,"tuff"),new Pad(105,165,2160,"tuff"),
            new Pad(104,165,2160,"obsidian")));
        final String site;
        final int realm,code;
        final List<Pad> pads;
        Route(String site,int realm,int code,List<Pad> pads){this.site=site;this.realm=realm;this.code=code;this.pads=pads;}
    }
    // No live component issues this capability. Future trusted host must
    // derive it from native victory, separate egg witness, exact roles and
    // verified same-faction admission. Merely walking never yields authority.
    record Seal(Route route,UUID deployment,String run,UUID battle,UUID guardian,UUID faction,String eggEvent,
                List<UUID> owners,int ticket,int group,long observedVictory,long observedSeal,long expires) {
        Seal {
            owners=List.copyOf(owners);
            if(route==null||!valid(deployment)||run==null||!run.matches("[a-f0-9]{32}")||!valid(battle)
                ||!valid(guardian)||!valid(faction)||eggEvent==null||!eggEvent.matches("[a-z0-9_:-]{1,96}")
                ||owners.size()!=2||owners.stream().anyMatch(p->!valid(p))||owners.getFirst().equals(owners.getLast())
                ||ticket<1||group<1||observedVictory<0||observedSeal<observedVictory||expires<=observedSeal
                ||expires-observedSeal>12000)throw new IllegalArgumentException("missing exact approved capstone lease");
        }
        private static boolean valid(UUID p){return p!=null&&(p.getMostSignificantBits()!=0||p.getLeastSignificantBits()!=0);}
        boolean current(long tick){return observedSeal<=tick&&tick<expires;}
    }
    record Position(double x,double y,double z) {
        boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
        boolean on(Pad p){return Math.abs(x-(p.x+.5))<=.36&&Math.abs(y-p.y)<=.08&&Math.abs(z-(p.z+.5))<=.36;}
        boolean nearStep(Position q){return Math.hypot(x-q.x,z-q.z)<=1.2&&Math.abs(y-q.y)<=1.25;}
    }
    record Tick(Seal authority,UUID owner,long savedTick,Object nativePlayer,Object connection,
                Position at,boolean authenticatedSeat,boolean grounded,Pad exactDryPad) {}
    record Sample(Seal seal,UUID owner,int role,List<Long> checkpointTicks,Pad last) {
        Sample { checkpointTicks=List.copyOf(checkpointTicks); }
    }
    private static final class Lane {
        Object player,connection;
        Position last;
        long tick=-1;
        final ArrayList<Long> marks=new ArrayList<>();
        Sample done;
        void reset(){
            player=null;connection=null;last=null;tick=-1;marks.clear();
        }
    }
    private final Seal bound;
    private final Lane[] lanes={new Lane(),new Lane()};
    private boolean retired;
    private final long[] latest={-1,-1};
    CapstoneReturnWitness(Seal seal){bound=Objects.requireNonNull(seal);}
    void absent(UUID owner){int i=bound.owners.indexOf(owner);if(i>=0)lanes[i].reset();}
    Optional<Sample> observe(Tick v){
        if (retired||v==null||v.owner()==null)return Optional.empty();
        int seat=bound.owners.indexOf(v.owner());
        if(seat<0)return Optional.empty();
        var lane=lanes[seat];
        if(lane.done!=null)return Optional.empty();
        if(!bound.equals(v.authority)||!bound.current(v.savedTick)||v.nativePlayer==null||v.connection==null
                ||v.at==null||!v.at.finite()||!v.authenticatedSeat){
            lane.reset();return Optional.empty();
        }
        if(v.savedTick<=latest[seat]){
            if(v.savedTick<latest[seat])lane.reset();
            return Optional.empty();
        }
        latest[seat]=v.savedTick;
        if(lane.last!=null&&(lane.tick+1!=v.savedTick||lane.player!=v.nativePlayer||lane.connection!=v.connection
                ||!v.at.nearStep(lane.last)))lane.reset();
        var path=bound.route.pads;
        var need=path.get(lane.marks.size());
        if(lane.last!=null)lane.last=v.at;
        if(v.grounded&&need.equals(v.exactDryPad)&&v.at.on(need)){
            lane.player=v.nativePlayer;lane.connection=v.connection;lane.last=v.at;
            lane.marks.add(v.savedTick);
        }
        if(lane.last!=null)lane.tick=v.savedTick;
        if(lane.marks.size()!=path.size())return Optional.empty();
        lane.done=new Sample(bound,v.owner,seat+1,lane.marks,path.getLast());
        lane.reset();
        return Optional.of(lane.done);
    }
    List<Sample> observations(){
        if(retired)return List.of();
        return Arrays.stream(lanes).map(l -> l.done).filter(Objects::nonNull).toList();
    }
    void retire(){retired=true;for(var l:lanes){l.reset();l.done=null;}}
}
