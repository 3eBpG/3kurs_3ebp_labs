#include <8051.h>

void main(void)
{
    unsigned char adc;

    while (1) {
        if (P02 == 0) {
            P3 = 0xEB;
        }
        else {
            P3 = 0xEF;
        }

        P35 = 0;
        adc = P1;
        P35 = 1;

        if (adc == 204) {
            // ????? 7 (????? A, B, C -> P27, P26, P25 = 0)
            P27 = 0; P26 = 0; P25 = 0; P24 = 1;
            P23 = 1; P22 = 1; P21 = 1; P20 = 1;
        }
        else {
            // ????? 6 (????? A, C, D, E, F, G -> ??? ????? P26 ? P20 = 0)
            P27 = 0; P26 = 1; P25 = 0; P24 = 0;
            P23 = 0; P22 = 0; P21 = 0; P20 = 1;
        }
    }
}