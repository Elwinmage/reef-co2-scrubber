CORE := ../../esphome/components/co2_scrubber
CXXFLAGS := -std=c++17 -O1 -g -Wall -Wextra -Werror -Wno-missing-field-initializers -fsanitize=address,undefined -I$(CORE) -I../../mqtt/src

test: test_core
	./test_core

test_core: test_core.cpp $(CORE)/scrubber_core.cpp $(CORE)/scrubber_core.h
	$(CXX) $(CXXFLAGS) -o $@ test_core.cpp $(CORE)/scrubber_core.cpp

clean:
	rm -f test_core
.PHONY: test clean
