import math,time
from BaseAI import BaseAI

defaultProbability  = 0.9
timeLimit = 0.15

class IntelligentAgent(BaseAI):
    def available_cell_count(self,grid):
        return len(grid.getAvailableCells())
    def average_tile_value(self,grid):
        total_value = sum(sum(row) for row in grid.map)
        num_value = grid.size *grid.size - len(grid.getAvailableCells())
        return math.log2(total_value/num_value)
    def max_in_corner(self,grid):
        max_tile = max(max(row) for row in grid.map)
        corners = [grid.map[0][0], grid.map[0][-1], grid.map[-1][0], grid.map[-1][-1]]
        return 1 if max_tile in corners else 0
    # def heuristic(self,grid,w1 = 2.5,w2 = 1.0,w3 = 1.5):
    #     return w1*self.available_cell_count(grid) + w2*self.average_tile_value(grid) + w3*self.max_in_corner(grid)

    def smoothness(self, grid):
        smoothness = 0
        for x in range(grid.size):
            for y in range(grid.size):
                value = grid.map[x][y]
                if value == 0:
                    continue
                value = math.log2(value)
                # Compare to right & down neighbor
                for dx, dy in ((1, 0), (0, 1)):
                    if x + dx < grid.size and y + dy < grid.size:
                        neighbor = grid.map[x + dx][y + dy]
                        if neighbor != 0:
                            neighbor = math.log2(neighbor)
                            smoothness -= abs(value - neighbor)
        return smoothness
    def monotonicity(self, grid):
        totals = [0, 0, 0, 0]  # [up, down, left, right]

        for x in range(grid.size):
            current = 0
            next = current + 1
            while next < grid.size:
                while next < grid.size and grid.map[x][next] == 0:
                    next += 1
                if next >= grid.size:
                    next -= 1
                current_value = math.log2(grid.map[x][current]) if grid.map[x][current] else 0
                next_value = math.log2(grid.map[x][next]) if grid.map[x][next] else 0
                if current_value > next_value:
                    totals[0] += next_value - current_value
                elif next_value > current_value:
                    totals[1] += current_value - next_value
                current = next
                next += 1

        # Repeat for columns (left/right)
        for y in range(grid.size):
            current = 0
            next = current + 1
            while next < grid.size:
                while next < grid.size and grid.map[next][y] == 0:
                    next += 1
                if next >= grid.size:
                    next -= 1
                current_value = math.log2(grid.map[current][y]) if grid.map[current][y] else 0
                next_value = math.log2(grid.map[next][y]) if grid.map[next][y] else 0
                if current_value > next_value:
                    totals[2] += next_value - current_value
                elif next_value > current_value:
                    totals[3] += current_value - next_value
                current = next
                next += 1

        return max(totals[0], totals[1]) + max(totals[2], totals[3])
    def heuristic(self, grid, w1=0.5, w2=1, w3=0.3, w4=0.8): # 0.5,1,0.3,0.7
        return (
            w1 * self.monotonicity(grid) +
            w2 * self.smoothness(grid) +
            w3 * self.max_in_corner(grid) +
            w4 * self.available_cell_count(grid)
        )
    

    def minimize(self,grid,startTime,alpha,beta,depth):
        if time.process_time()-startTime > timeLimit or depth <= 0:
            return self.heuristic(grid),self.heuristic(grid)
        
        min_Uitility_2 = float("inf")
        min_Uitility_4 = float("inf")
        cells = grid.getAvailableCells()
        for i in [2,4]:
            for cell in cells:
                if cell and grid.canInsert(cell):
                    new_grid = grid.clone()
                    new_grid.setCellValue(cell, i)
                    _,utility = self.maximize(new_grid,startTime,alpha,beta,depth - 1)
                    if i == 2:
                        if utility < min_Uitility_2:
                            min_move,min_Uitility_2 = cell,utility
                        if alpha >= min_Uitility_2:
                            break
                        if min_Uitility_2 < beta:
                            beta = min_Uitility_2
                    else:
                        if utility < min_Uitility_4:
                            min_move,min_Uitility_4 = cell,utility
                        if alpha >= min_Uitility_4:
                            break
                        if min_Uitility_4 < beta:
                            beta = min_Uitility_4
                else:
                    print("fail to pick random cell to insert!!!")
        return min_Uitility_2,min_Uitility_4


    def chance(self,grid,startTime,alpha,beta,depth):
        Utility_2,Utility_4 = self.minimize(grid,startTime,alpha,beta,depth -1)
        expected_value = defaultProbability * Utility_2 + (1-defaultProbability) * Utility_4
        return expected_value
    
    def maximize(self,grid,startTime,alpha,beta,depth):
        if time.process_time()-startTime > timeLimit or depth <=0:
            return None,self.heuristic(grid)
        
        max_Utility = -float("inf")
        max_move = None
        moveset = grid.getAvailableMoves()
        if not moveset:
            return None,self.heuristic(grid)
        # print(moveset)
        for move,moved_grid in moveset:
            expected_value = self.chance(moved_grid,startTime,alpha,beta,depth)
            if max_Utility < expected_value:
                max_move,max_Utility = move,expected_value
            if max_Utility >= beta:
                break
            if max_Utility > alpha:
                alpha = max_Utility

        return max_move,max_Utility
        
    def expectiminimax(self,grid):
        startTime = time.process_time()
        max_move, max_utility = self.maximize(grid,startTime,-float("inf"),float("inf"),depth = 4)
        return max_move


    def getMove(self, grid):
        # max_expected_value = -1
        # max_moved = -float("inf")
        # moveset = grid.getAvailableMoves()
        # each_move_timeLimit = timeLimit/len(moveset)
        # for move,moved_grid in moveset:
        move = self.expectiminimax(grid)
            # if expected_value > max_expected_value:
            #     max_expected_value = expected_value
            #     max_moved = move

        return move
        