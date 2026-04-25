#include <wire.h>
#include <adafruit_ads1015.h>

class CircularBuffer
{
    private int currentIndex = 0;
    private int bufferSize = 0;
    private int[] buffer;
    
    public CircularBuffer(int size)
    {
        bufferSize = size;
        buffer = new int[size];
    }
    
    virtual public ~CircularBuffer()
    {
        delete buffer;
    }
    
    public void Add(int value)
    {
        currentIndex = (currentIndex + 1) % size;
        buffer[currentIndex] = value;
    }
    
    // Return the nth entry from current... 
    //   negative values go backwards
    public int Get(int index)
    {
        int index = (currentIndex + index) % size;
        return buffer[index];
    }
}

CircularBuffer buffer = new CircularBuffer(100);
int LastSpeed = 0;

void main(int argc, int argv)
{
    PIN = 11;
    
    // Tell the A/D converter to generate an interrupt when the input crosses a threshold
    //
    ads1015.begin();
    
    ads.setGain(GAIN_TWOTHIRDS);  // 2/3x gain +/- 6.144V  1 bit = 3mV      0.1875mV (default)
   // ads.setGain(GAIN_ONE);        // 1x gain   +/- 4.096V  1 bit = 2mV      0.125mV
   // ads.setGain(GAIN_TWO);        // 2x gain   +/- 2.048V  1 bit = 1mV      0.0625mV
   // ads.setGain(GAIN_FOUR);       // 4x gain   +/- 1.024V  1 bit = 0.5mV    0.03125mV
   // ads.setGain(GAIN_EIGHT);      // 8x gain   +/- 0.512V  1 bit = 0.25mV   0.015625mV
   // ads.setGain(GAIN_SIXTEEN);    // 16x gain  +/- 0.256V  1 bit = 0.125mV  0.0078125mV

    ads1015.start_comparator_single_ended(0, 1000);
    
    wiringPiSetup();
    if (wiringPiISR(PIN, INT_EDGE_RISING, &interrupt))
    {
        try
        {   while (true)
            {
                // wait for 1 second (1000 milliseconds)
                delay(1000);
                
                piLock(0);
                int timenow =  buffer(0);
                int delta = timenow - buffer(-10);
                piUnlock(0);
                
                int microsPerCycle = delta/10;
                
                double speed = fit(microsPerCycle);
                
                print speed;
            }
        }
        catch(Exception e)
        {
        }
        
    }
    
}

/*
    Fit the time between cycles in microseconds to speed
*/
int speed(int microsPerCycle)
{
    // Fit the current microseconds/cycle to boat speed
    //
    lastSpeed = fit(microsPerCycle, heelAngle, seaState, lastSpeed);
    return lastSpeed;
}

int fit(int microsPerCycle, heelAngle, seaState, lastSpped)
{
    return microsPerCycle;
}

// When an interrupt from the speedo occurs, simply record the time
void interrupt()
{
    piLock(0);
    buffer.Add( micros() );
    piUnlock(0);
}

