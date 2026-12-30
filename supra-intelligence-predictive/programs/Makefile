CXX ?= g++
CXXFLAGS ?= -std=c++17 -O3 -Wall -Wextra

forest.so: forest.cpp
	$(CXX) $(CXXFLAGS) -fPIC -shared $< -o $@

.PHONY: check
check: forest.so
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -W error -m unittest -v
