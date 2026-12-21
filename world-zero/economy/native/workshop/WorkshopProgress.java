package origins.workshop;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

/** Exact progression data kept with native player inventory. Legacy scores are not imported. */
record WorkshopProgress(List<Integer> rank,List<Integer> practice,List<Integer> xp,List<Integer> firstPaid){
    WorkshopProgress { rank=List.copyOf(rank);practice=List.copyOf(practice);xp=List.copyOf(xp);firstPaid=List.copyOf(firstPaid); }
    static final Codec<WorkshopProgress> CODEC=RecordCodecBuilder.<WorkshopProgress>create(x->x.group(
        Codec.INT.listOf().fieldOf("rank").forGetter(WorkshopProgress::rank),
        Codec.INT.listOf().fieldOf("practice").forGetter(WorkshopProgress::practice),
        Codec.INT.listOf().fieldOf("xp").forGetter(WorkshopProgress::xp),
        Codec.INT.listOf().fieldOf("first_paid").forGetter(WorkshopProgress::firstPaid)
    ).apply(x,WorkshopProgress::new)).validate(v->v.valid()?DataResult.success(v):DataResult.error(()->"invalid Workshop progression"));
    boolean valid(){return rank.size()==3&&rank.stream().allMatch(x->x>=0&&x<Integer.MAX_VALUE)&&practice.size()==9&&practice.stream().allMatch(x->x>=0&&x<Integer.MAX_VALUE)&&xp.size()==3&&xp.stream().allMatch(x->x>=0&&x<=576)&&firstPaid.equals(List.copyOf(new TreeSet<>(firstPaid)))&&firstPaid.stream().allMatch(x->x>=10&&x<=50&&x%10==0);}
    private static String json(List<Integer> v){return v.toString().replace(" ","");}
    String digest(){
        if(!valid())throw new IllegalArgumentException("invalid Workshop progression");
        String text="origins/workshop-native-cas/1\n{\"first_paid\":"+json(firstPaid)+",\"practice\":"+json(practice)+",\"rank\":"+json(rank)+",\"xp\":"+json(xp)+"}";
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8)));}catch(Exception e){throw new IllegalStateException(e);}
    }
}
