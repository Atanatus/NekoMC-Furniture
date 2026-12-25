package nekomc.cinema;

import java.nio.charset.StandardCharsets;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

public final class CinemaPayloads {
    private CinemaPayloads(){}
    public record State(byte[] raw) implements CustomPacketPayload {
        public static final Type<State> TYPE=new Type<>(Identifier.fromNamespaceAndPath("nekomc","cinema_state"));
        public static final StreamCodec<RegistryFriendlyByteBuf,State> CODEC=StreamCodec.of((buf,p)->buf.writeBytes(p.raw),buf->{
            int n=buf.readableBytes();
            if(n<=0||n>CinemaSnapshot.MAX_BYTES){buf.skipBytes(n);return new State(new byte[0]);}
            byte[] data=new byte[n];buf.readBytes(data);return new State(data);
        });
        public State{raw=raw.clone();}
        @Override public byte[] raw(){return raw.clone();}
        @Override public Type<State> type(){return TYPE;}
    }
    public record Hello() implements CustomPacketPayload {
        public static final Type<Hello> TYPE=new Type<>(Identifier.fromNamespaceAndPath("nekomc","cinema_hello"));
        private static final byte[] HELLO="{\"version\":1,\"consent\":true}".getBytes(StandardCharsets.UTF_8);
        public static final StreamCodec<RegistryFriendlyByteBuf,Hello> CODEC=StreamCodec.of((buf,p)->buf.writeBytes(HELLO),buf->{buf.skipBytes(buf.readableBytes());return new Hello();});
        @Override public Type<Hello> type(){return TYPE;}
    }
}
