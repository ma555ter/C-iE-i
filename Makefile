TARGET = ciei/libciei.so
OBJ = build/ciei_kernel.o

all: $(TARGET)
$(OBJ): src/ciei_kernel.asm
	nasm -f macho64 $< -o $@
$(TARGET): $(OBJ)
	gcc -dynamiclib $< -o $@
test: all
	PYTHONPATH=. python3 -c "from ciei.tower504 import FanoTower504Game; g = FanoTower504Game(); print(g.make_move(*g.choose_ai_move()))"
.PHONY: all test
