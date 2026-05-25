from collections import defaultdict
from copy import copy
from itertools import permutations

NUM_PLAYERS = 4
NUM_PLAYERS_ADVANCE = 2
ADVANCE_WINS = 2
ELIMINATE_LOSSES = 2


def main():
    """Run the tournament simulation and print the TGP and games distribution."""
    player_wins = NUM_PLAYERS * [0]
    player_losses = NUM_PLAYERS * [0]
    starting_probability = 1.0
    starting_tgp = 0.0
    games_by_num_players: defaultdict[int, int] = defaultdict(int)
    round_results = generate_results(
        player_wins,
        player_losses,
        starting_probability,
        starting_tgp,
        games_by_num_players,
    )
    total_tgp = 0.0
    total_probability = 0.0
    probability_by_num_p_games: defaultdict[tuple[int, int, int], float] = defaultdict(
        float
    )
    for probability, tgp, gbp in round_results:
        total_tgp += probability * tgp
        total_probability += probability
        assert len(gbp) <= 3
        num_4p_games = gbp[4]
        num_3p_games = gbp[3]
        num_2p_games = gbp[2]
        probability_by_num_p_games[(num_4p_games, num_3p_games, num_2p_games)] += (
            probability
        )

    assert abs(total_probability - 1.0) < 1e-10
    print(f"Total TGP: {total_tgp}%")
    for (n4, n3, n2), prob in sorted(
        probability_by_num_p_games.items(), key=lambda x: -x[1]
    ):
        print(f"{prob * 100:.2f}%  {n4}x4p, {n3}x3p, {n2}x2p")


def generate_results(
    player_wins: list[int],
    player_losses: list[int],
    starting_probability: float,
    starting_tgp: float,
    games_by_num_players: defaultdict[int, int],
) -> list[tuple[float, float, defaultdict[int, int]]]:
    """Recursively enumerate all possible round outcomes.

    Starting from the given win/loss state, on each call it first checks if
    a round is complete based on the player wins/losses, advancement wins,
    elimination losses, and number of players advancing. If the round is over
    the result is returned.

    If the round continues, (non-advanced, non-eliminated) players compete in
    a single game. Each finishing order (permutation) is equally likely.
    Win/loss totals, probability, TGP and games totals are updated, then the
    function calls itself to check for round completion or to generate more
    games, and collects the results.

    TGP is 2 * players_in_game, discounted if some players have already advanced.

    Args:
        player_wins: Win count for each player.
        player_losses: Loss count for each player.
        starting_probability: Probability up to this point
            (should be 1 for initial call).
        starting_tgp: Accumulated TGP up to this point
            (should be 0 for initial call).
        games_by_num_players: Dictionary of games by number of players
            up to this point.

    Returns:
        List of (probability, total_tgp, games_by_num_players) tuples,
        one for each possible round outcome.
    """
    num_players = len(player_wins)
    assert num_players == len(player_losses)
    advanced_i: list[int] = []
    eliminated_i: list[int] = []
    playing_i: list[int] = []
    round_results: list[tuple[float, float, defaultdict[int, int]]] = []

    for i in range(num_players):
        if player_wins[i] == ADVANCE_WINS:
            advanced_i.append(i)
        elif player_losses[i] == ELIMINATE_LOSSES:
            eliminated_i.append(i)
        else:
            playing_i.append(i)
    if len(advanced_i) == NUM_PLAYERS_ADVANCE:
        # round is over
        return [(starting_probability, starting_tgp, games_by_num_players)]
    if num_players - len(eliminated_i) == NUM_PLAYERS_ADVANCE:
        # round is over
        return [(starting_probability, starting_tgp, games_by_num_players)]
    players_in_game = len(playing_i)
    assert players_in_game >= 2
    games_by_num_players[players_in_game] += 1
    possible_game_results = list(permutations(playing_i))
    # running probability of the round reaching one of these game results
    probability_of_result = starting_probability / len(possible_game_results)
    # tgp for game is 4% * multiplier for number of player (1.5 for 3 players, 2 for 4 or more)
    # if players have already advanced tgp is discounted based on the number of advancing players in the game
    tgp_for_game = (
        4 * min((4, len(playing_i))) / 2 * (1 - len(advanced_i) / NUM_PLAYERS_ADVANCE)
    )
    total_tgp = starting_tgp + tgp_for_game

    for game_result in possible_game_results:
        game_result_player_wins = copy(player_wins)
        game_result_player_losses = copy(player_losses)
        game_result_player_wins[game_result[0]] += 1
        game_result_player_losses[game_result[-1]] += 1
        round_results.extend(
            generate_results(
                game_result_player_wins,
                game_result_player_losses,
                probability_of_result,
                total_tgp,
                copy(games_by_num_players),
            )
        )
    return round_results


if __name__ == "__main__":
    main()
