"""EMUSHI SAKURABA AUG 2025"""

"version: 0.10.0"


import numpy as np
O = np.zeros
I = np.eye
undefined_conductance = 0.4 #pricipally can be any value since it will cancel

class ResistorGrid:
    def __init__(self, node_num):
        self.N = node_num

        self.conductances = O((self.N, self.N)); self.short_conductances = O((self.N,self.N))
        self.capacitances = O((self.N, self.N))
        
        self.shorts = I(self.N)

        self.emf_currents =O((self.N,self.N)); self.short_emf_currents = O((self.N,self.N))
        self.initial_charges = O((self.N,self.N))

        self.terminal_currents = O(self.N); self.terminated = False

        self.potentials = O(self.N)
        self.currents=O((self.N,self.N)); self.charges =O((self.N,self.N))
        self.calculated = False


    def calculate_infinity(self,terminals, repetend):
        R_tot = 0
        R_1 = 0
        if terminals[0] not in repetend or terminals[1] not in repetend:
            raise IndexError
        for n in range(len(repetend)-1):
            R_tot += 1/self.conductances[repetend[n],repetend[n+1]]\
                if self.short_conductances[repetend[n],repetend[n+1]] == 0 else 0
        for n in range(min(repetend.index(terminals[1]),repetend.index(terminals[0])),
                       max(repetend.index(terminals[1]),repetend.index(terminals[0]))):
            R_1 += self.conductances[repetend[n],repetend[n+1]]
        R_x = 0.5*(R_tot-R_1 + np.sqrt((R_tot-R_1)*(3*R_1+R_tot)))

        return R_x

    def connect(self, node_1:int, node_2:int,
                resistance=1,  emf=0,         
                capacitance=0, C_initial_Q =0,
                constant_current:int|None=None,
                ignore_repeated=False, infinite_repetend:tuple|None=None):
        """add a battery/wire/resistor between node_1 and node_2.\npositive emf when V_node_1 > V_node_2.\n
        positive constant_current when flowing into node_1\n(constant_current and capcitor does not support resistance, leave it as default.)\n
        connecting two nodes with batteries of different emfs in parallel is invalid.
        If done, the emf taken will be their average\n positive C_initial Q when node_1 is the positive side
        if ignore_repeated, the second onwards connections of the given pair of nodes will be dismissed\n
        inifinity_reptend is a tuple of nodes that indicates a path of 
        so-far connected resistors which include node_1 and node_2, 
        between which the path is connected again unitl infinity (emf, ccs and cap not supported in infinite_repetend)"""

        if infinite_repetend:
            resistance=self.calculate_infinity((node_1,node_2),infinite_repetend)
        if node_1 == node_2: return None
        if self.conductances[node_1][node_2] !=0 and ignore_repeated: return None

        if resistance == 0: #0-R battery
            conductances_like = self.short_conductances; currents_like = self.short_emf_currents
            conductance_like = undefined_conductance; current_like = emf*undefined_conductance
            
            S_ = I(self.N) ; S_[[[node_1, node_1], 
                                 [node_2, node_2]],
                                [[node_1, node_2], 
                                 [node_1, node_2]]]  = np.array(((1, 1),
                                                                 (1, 1)))
            self.shorts = np.sign(np.matmul(self.shorts,S_) + np.matmul(S_,self.shorts))

        elif constant_current:
            conductances_like = self.conductances; currents_like = self.emf_currents
            conductance_like = 0; current_like = constant_current
        elif capacitance:
            conductances_like = self.capacitances; currents_like = self.initial_charges
            conductance_like = capacitance; current_like = C_initial_Q
        else: #normal battery
            conductances_like = self.conductances; currents_like = self.emf_currents
            conductance_like = 1/resistance; current_like = emf/resistance

        # when repeated, consider as in-parallel 
        conductances_like[[[node_1, node_1], 
                           [node_2, node_2]],
                          [[node_1, node_2], 
                           [node_1, node_2]]]  += np.array(((-1, 1),
                                                            ( 1,-1)))*conductance_like
        currents_like[[node_1, node_2],
                      [node_2, node_1]]   += np.array((-1, 1)) * current_like
        

    def is_closed(self, potential_zero=0):
        "a closed circuit"
        self.v0 = potential_zero

    def terminates_at(self, node_1, node_2, proposed_current = 1):
        "an open circuit with terminals at node_1 and node_2"
        self.v0, self.v1= node_1, node_2
        self.terminal_currents = O(self.N)
        self.terminal_currents[[self.v0,self.v1]] = [proposed_current,-proposed_current] 
        #alt. code: self.connect(self.v0,self.v1,constant_current=-proposed_current) 
        self.terminated = True


    def calculate(self):
        "calculate the potential at each node. attribute potential_differences[i,j] = V_i - V_j"
        M = np.matmul(self.shorts, self.conductances) + self.short_conductances
        J = np.matmul(self.shorts, self.emf_currents.sum(1)+ self.terminal_currents) + self.short_emf_currents.sum(1)
        disconnecteds = (M==0).all(axis=1) * (J==0)# nodes not connected by infinite R to the network
        M += (disconnecteds*self.capacitances).T #compensate the lack of resisstance info by cap info
        J += disconnecteds*self.initial_charges.sum(1)

        J[self.v0] = 0; M[self.v0] = I(self.N)[self.v0] ; M[:,self.v0] = I(self.N)[:,self.v0]

        self.potentials = np.matmul(np.linalg.inv(M),J)
        self.potential_differences  =   - np.outer(np.ones(self.N),self.potentials)\
                                + np.outer(self.potentials,np.ones(self.N)) 
        self.calculated = True
        return np.round(self.potentials,14)
    

    def obtain_currents(self):
        "currents[i,j] is positive when the current is from i to j"
        if not self.calculated: return None
        self.currents = (self.potential_differences*self.conductances + self.emf_currents)\
                                / (np.ones((self.N,self.N))-self.shorts)
        return np.round(self.currents,14)
    
    def obtain_charges(self):
        "charges[i,j] is positive when i is positive"
        if not self.calculated: return None
        self.charges = self.potential_differences*self.capacitances
        return self.charges

    def obtain_equivalent(self):
        if not self.terminated or not self.calculated: return None
        potentials = self.potentials.copy()
        V1 = self.potentials[self.v1]                                 #case 1 (I=1)
        self.terminates_at(self.v0,self.v1,2); self.calculate()       #case 2 (I=1+1=2)
        V2 = self.potentials[self.v1]
        R = V2 - V1; EMF = R - V1
        self.potentials = potentials
        return (np.round(R,14),np.round(EMF,14))









# (D_m, n) -> v(m,n)

