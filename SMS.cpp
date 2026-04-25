#include <SPI.h>

                      //   0     1     2     3     4     5     6     7     8     9
const uint8_t nums[] = { 0xEE, 0x22, 0x7C, 0x76, 0xB2, 0xD6, 0xDE, 0x62, 0xFE, 0xF6 };
const uint8_t dot = 0x01;
bool column = true;
uint8_t disp[5];

void main(int argc, char[] argv)
{
    setup();
    loop();
}


void setup()
{
   SPI.begin();   
   SPI.setBitOrder(MSBFIRST);
   SPI.setDataMode(SPI_MODE2); 
        pinMode(13, OUTPUT);
   /*
      At CPOL=1 the base value of the clock is one (inversion of CPOL=0)
      For CPHA=0, data is captured on clock's falling edge and data is propagated on a rising edge.
      Mode    CPOL    CPHA
      0       0       0
      1       0       1
      2       1       0
      3       1       1
   */
}

void loop()
{
   // Display system uptime
   disp[0] = column ? 0xFF : 0x00; // if column = true then display[0] = 0xFF else display[0] = 0x00

   uint16_t secs = millis() / 1000;
   uint16_t mins = secs / 60;
   secs %= 60;
   disp[1] = nums[(mins / 10) % 10]; // Tens of minutes
   disp[2] = nums[mins % 10];
   disp[3] = nums[(secs / 10) % 10]; // Tens of seconds
   disp[4] = nums[secs % 10];

   for (uint8_t i = 0; i < 5; i++){
                digitalWrite(13, HIGH);
      SPI.transfer(~disp);
                digitalWrite(13, LOW);
                }
   // if you want to turn the dot on, you should use the following:
   // SPI.transfer(~(display | dot));
   // ~ is a binary inverse. If your binary value is 00011010 its inverse will be 11100101, just as the datasheet requires.

   column = !column;
   delay(500);
        
}