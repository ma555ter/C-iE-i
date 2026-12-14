ASM = nasm
CC = gcc
ASMFLAGS = -f elf64
LDFLAGS = -shared

UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Darwin)
ASMFLAGS = -f macho64
LDFLAGS = -dynamiclib
endif

TARGET = ciei/libciei.so
OBJ = build/ciei_kernel.o

all: $(TARGET)

build:
mkdir -p build

$(OBJ): src/ciei_kernel.asm | build
$(ASM) $(ASMFLAGS) $< -o $@

$(TARGET): $(OBJ)
$(CC) $(LDFLAGS) $< -o $@

test: all
PYTHONPATH=. python3 -c "from ciei.tower504 import FanoTower504Game; g = FanoTower504Game(); print(g.make_move(*g.choose_ai_move()))"

clean:
rm -rf build $(TARGET)

.PHONY: all test clean
