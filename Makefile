CXX ?= g++
CXXFLAGS ?= -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror
.PHONY: all test run clean
all: build/reserve-engine

build/reserve-engine: engine/src/main.cpp engine/src/planner.cpp engine/include/reserve/planner.hpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -Iengine/include engine/src/main.cpp engine/src/planner.cpp -o $@

test: all
	python3 -m unittest discover -s tests -v

run: all
	python3 -m uvicorn server.app:app --host 127.0.0.1 --port 8000

clean:
	rm -rf build
