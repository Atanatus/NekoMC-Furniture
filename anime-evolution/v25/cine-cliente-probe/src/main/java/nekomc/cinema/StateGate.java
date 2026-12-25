package nekomc.cinema;

import java.util.Optional;

/** Single connection's opt-in gate. Never opens a browser; caller must request view separately. */
public final class StateGate {
    private boolean joined;
    private long revision=-1;
    public synchronized void optIn(){joined=true;}
    public synchronized boolean joined(){return joined;}
    public synchronized Optional<CinemaSnapshot> accept(byte[] bytes){
        if(!joined)return Optional.empty();
        Optional<CinemaSnapshot> parsed=CinemaSnapshot.parse(bytes);
        if(parsed.isEmpty()||parsed.get().revision()<=revision)return Optional.empty();
        revision=parsed.get().revision();return parsed;
    }
    public synchronized void disconnect(){joined=false;revision=-1;}
}
