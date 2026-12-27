#!/bin/bash
# linken.sh <quelle> <objekte> <ausgabe>
Q=$1; O=$2; A=$3; Z=$(dirname "$(readlink -f "$0")")/ziel
G=/usr/lib/gcc-cross/arm-linux-gnueabihf/10
C=$(for c in crti crtn crtbegin crtend; do arm-linux-gnueabihf-g++-10 -print-file-name=$c.o; done); set -- $C
arm-linux-gnueabihf-g++-10 -no-pie -nostartfiles -nodefaultlibs -Wl,-dynamic-linker,/lib/ld-linux-armhf.so.3 \
 -Wl,--allow-shlib-undefined -Wl,-rpath-link,$Z -Wl,-z,norelro -Wl,--no-as-needed -o $A.elf \
 $Z/crt1.o $1 $3 $(find $O -name '*.o' | sort) \
 -L$Q/lib/imlib2 -L$Q/lib/bluetooth /usr/arm-linux-gnueabihf/lib/libstdc++.so.6 $Z/libm.so.6 $Z/librt.so.1 -lfreetype -lbz2 -lpng16 -lz -lImlib2 $Z/libdl.so.2 -lbluetooth $Z/libpthread.so.0 $Z/libc.so.6 $Z/libc_nonshared.a -lgcc -l:libgcc_s.so.1 $4 $2 || exit 1
arm-linux-gnueabihf-strip -o $A $A.elf
arm-linux-gnueabihf-readelf -d $A | grep NEEDED | sed 's/.*\[//;s/\]//' | tr '\n' ' '; echo
arm-linux-gnueabihf-objdump -T $A | grep -o "GLIBC[A-Z]*_[0-9.]*" | sort -Vu | tr '\n' ' '; echo; ls -la $A
