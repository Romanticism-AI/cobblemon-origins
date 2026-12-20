package origins.partybond.root;

import java.nio.ByteBuffer;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;

/** Fixed private proposal only, deliberately has no active/authorized representation. */
final class HunterGrantAudit {
    enum Requested { NORMAL, FLYING }
    private static final int MAGIC=0x4f574831; // OWH1
    static final int ROW_BYTES=16+16*10;
    record Proposal(UUID deployment,UUID boot,UUID session,UUID account,UUID pidgey,UUID entity,
                    UUID specimen,UUID encounter,UUID request,UUID realm,int tick,int expires,Requested requested) {
        boolean valid(){
            if(requested==null||tick<0||expires<=tick||expires-tick>1200)return false;
            var ids=new HashSet<UUID>();
            for(UUID id:new UUID[]{deployment,boot,session,account,pidgey,entity,specimen,encounter,request,realm})
                if(!HunterSessionScope.valid(id)||!ids.add(id))return false;
            return true;
        }
        byte[] canonical(){
            if(!valid())throw new IllegalArgumentException("invalid Hunter proposal");
            var b=ByteBuffer.allocate(ROW_BYTES).putInt(MAGIC).putInt(tick).putInt(expires).putInt(requested.ordinal());
            for(UUID id:List.of(deployment,boot,session,account,pidgey,entity,specimen,encounter,request,realm))
                b.putLong(id.getMostSignificantBits()).putLong(id.getLeastSignificantBits());
            return b.array();
        }
        @Override public String toString(){return "[private Hunter grant proposal, not authority]";}
    }
    static Proposal parse(byte[] bytes) {
        if(bytes==null||bytes.length!=ROW_BYTES)return null;
        var b=ByteBuffer.wrap(bytes);
        if(b.getInt()!=MAGIC)return null;
        int tick=b.getInt(),expires=b.getInt(),type=b.getInt();
        if(type<0||type>=Requested.values().length)return null;
        UUID[] id=new UUID[10];
        for(int i=0;i<id.length;i++)id[i]=new UUID(b.getLong(),b.getLong());
        var value=new Proposal(id[0],id[1],id[2],id[3],id[4],id[5],id[6],id[7],id[8],id[9],
            tick,expires,Requested.values()[type]);
        return value.valid()?value:null;
    }
}
