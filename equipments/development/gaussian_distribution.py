from matplotlib import pyplot
import math

import numpy as np

'''
p = raw_input("Please enter the p: ")
print "you entered", p

q = raw_input("Please enter the q: ")
print "you entered", q
'''

def calculate_distribution(num_of_val, scatter):
    #initialize
    N=num_of_val #step number
    #s1=0.5 #right step probability
    #s2=0.5 #left step probabilty
    p=0.5
    q=0.5
    #scatter=1
    n1_except=p*N
    n2_except=q*N

    #print(n1_except)
    #print(n2_except)


    #calculate the  scatter
    scatter_n2=scatter_n1=math.sqrt(p*q*N)*scatter
    rel_scatter_n1=scatter_n1/(p*N)
    rel_scatter_n2=scatter_n2/(q*N)

    W1_result=" "
    W2_result=" "
    step_result=" "


    print(scatter_n1)
    #calculate the gauss function
    for i in range(1, N):
        n1=i
        n2=i
        #scatter_n1=math.sqrt(0.2) #for check
        #n1_except=100 # for chect


        K1=(math.e)**(-(((n1-n1_except)**2)/(2*(scatter_n1**2)))) #calculate the exponential element
        W1_n=(1/(math.sqrt(2*(math.pi)*(scatter_n1**2))))*K1 #calculate the gaussian function

        K2 = (math.e) ** (-(((n2 - n2_except) ** 2) / (2 * (scatter_n2 ** 2))))  # calculate the exponential element
        W2_n = (1 / (math.sqrt(2 * (math.pi) * (scatter_n2 ** 2)))) * K2  # calculate the gaussian function


        if i==1:
            W1_result=W1_result+str(W1_n)
            W2_result = W2_result + str(W2_n)
            step_result=step_result+str(n1)
        else:
            W1_result = W1_result + ','+str(W1_n)
            W2_result = W2_result + ',' + str(W2_n)
            step_result = step_result + ','+str(n1)

    #print(step_result)
    #print(W1_result)

    x = np.fromstring(step_result, dtype=float, sep=',')
    y1 = np.fromstring(W1_result, dtype=float, sep=',')
    y2 = np.fromstring(W2_result, dtype=float, sep=',')

    '''
    pyplot.clf()
    pyplot.cla()
    pyplot.clf()
    
    pyplot.figure(1)
    
    
    
    pyplot.subplot(211)
    pyplot.plot(x, y1)
    
    pyplot.ylabel('W(n1)')
    pyplot.xlabel('n1 [right step number]')
    pyplot.title('Gaussian dispersion')
    
    pyplot.subplot(212)
    pyplot.plot(x,y2)
    
    pyplot.ylabel('W(n2)')
    pyplot.xlabel('n2 [left step number]')
    
    
    pyplot.show()
    '''
    #magnify the values

    y1=1000*y1
    #offse
    y1=y1#-150

    return list(y1)


#calculate_distribution(800)