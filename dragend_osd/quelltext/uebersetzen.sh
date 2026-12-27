#!/bin/bash
# uebersetzen.sh <quelle> <objekte> - GCC 10 wie das Original, Kopfdateien
# der glibc 2.28 (von zig), damit das Ergebnis auf dem MiSTer laeuft.
cd "$1" || exit 1; export O=$2; mkdir -p $O
Z=$(python3 -c "import ziglang,os;print(os.path.dirname(ziglang.__file__))")/lib/libc/include
G=/usr/lib/gcc-cross/arm-linux-gnueabihf/10
X=/usr/arm-linux-gnueabihf/include/c++/10
export CSYS="-nostdinc -isystem $G/include -isystem $Z/arm-linux-gnu -isystem $Z/generic-glibc -isystem $Z/arm-linux-any -isystem $Z/any-linux-any -D__GLIBC_MINOR__=28"
export XSYS="-nostdinc -isystem $X -isystem $X/arm-linux-gnueabihf -isystem $X/backward ${CSYS#-nostdinc}"
export INC="-I./ -I./lib/libco -I./lib/miniz -I./lib/md5 -I./lib/lzma -I./lib/zstd/lib -I./lib/libchdr/include -I./lib/bluetooth -I./lib/serial_server/library"
export F="-march=armv7-a -mfpu=neon -mfloat-abi=hard -mthumb -O3 -w -Wno-psabi -fno-strict-aliasing -U_FORTIFY_SOURCE -fno-stack-protector -fno-stack-clash-protection -fno-pie"
export VD=${VD:-261203}
ueb(){ f=$1; o=$O/$(echo $f | tr / _).o; [ $o -nt $f ] && exit 0
 D=(-D_7ZIP_ST '-DPACKAGE_VERSION="1.3.3"' -DHAVE_LROUND -DHAVE_STDINT_H -DHAVE_STDLIB_H -DHAVE_SYS_PARAM_H -DENABLE_64_BIT_WORDS=0 -D_FILE_OFFSET_BITS=64 -D_LARGEFILE64_SOURCE "-DVDATE=\"$VD\"")
 case $f in
 *.png) arm-linux-gnueabihf-ld -r -b binary -o $o $f;;
 *.c) arm-linux-gnueabihf-gcc-10 $INC $CSYS "${D[@]}" $F -std=gnu99 -c $f -o $o;;
 *) arm-linux-gnueabihf-g++-10 $INC $XSYS "${D[@]}" $F -std=gnu++14 -c $f -o $o;; esac || { rm -f $o; echo "FEHLER $f"; }; }
export -f ueb
ls *.png *.c ./lib/miniz/*.c ./lib/md5/*.c ./lib/lzma/*.c ./lib/zstd/lib/common/*.c ./lib/zstd/lib/decompress/*.c ./lib/libchdr/*.c lib/libco/arm.c *.cpp ./lib/serial_server/library/*.cpp ./support/*/*.cpp | xargs -P2 -I{} bash -c 'ueb {}'
echo FERTIG
