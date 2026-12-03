# Host build of the reference firmware modules + simulations (gcc / clang)
CFLAGS = -O2 -Wall -Wextra -std=c11
all: sim sim_llc
sim: sim_session.c bridge.c bridge.h
	$(CC) $(CFLAGS) -o $@ sim_session.c bridge.c -lm
sim_llc: sim_llc.c llc_ctrl.c llc_ctrl.h
	$(CC) $(CFLAGS) -o $@ sim_llc.c llc_ctrl.c -lm
test: all
	./sim && ./sim weld_k1 && ./sim weld_k2 && ./sim_llc
clean:
	rm -f sim sim_llc
