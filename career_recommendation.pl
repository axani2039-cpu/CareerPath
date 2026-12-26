% =========================================================
% Member 3 - Career Recommendation
% Works with:
%   knowledge_base.pl
%   studentprofile.pl
%
% Required predicates from the other files:
%   career/1
%   required_skill/2
%   career_interest/2
%   student_interest/2
% =========================================================

% An interest matches a career when the knowledge base lists it
% in career_interest/2.
matched_interests(StudentID, Career, Matches) :-
    findall(
        Interest,
        (
            student_interest(StudentID, Interest),
            career_interest(Career, Interest)
        ),
        RawMatches
    ),
    sort(RawMatches, Matches).

% Score = number of distinct student interests that match
% the career's interests.
match_score(StudentID, Career, Score) :-
    career(Career),
    matched_interests(StudentID, Career, Matches),
    length(Matches, Score).

% A career is recommended only if at least one interest matches.
suitable_career(StudentID, Career) :-
    match_score(StudentID, Career, Score),
    Score > 0.

% Detailed recommendation:
% Career name, match score, and the matched interests.
career_recommendation(StudentID, Career, Score, Matches) :-
    suitable_career(StudentID, Career),
    matched_interests(StudentID, Career, Matches),
    length(Matches, Score).

% Return ALL matching careers, sorted from highest score to lowest.
% Ties are ordered alphabetically by career name.
% Result format: rec(Career, Score, MatchedInterests)
recommend_careers(StudentID, Recommendations) :-
    findall(
        key(NegScore, Career)-rec(Career, Score, Matches),
        (
            career_recommendation(StudentID, Career, Score, Matches),
            NegScore is -Score
        ),
        Unsorted
    ),
    keysort(Unsorted, Sorted),
    extract_recommendations(Sorted, Recommendations).

extract_recommendations([], []).
extract_recommendations([_-Recommendation | Rest], [Recommendation | Tail]) :-
    extract_recommendations(Rest, Tail).

% Return only the first N recommendations.
top_recommendations(StudentID, N, Recommendations) :-
    integer(N),
    N >= 0,
    recommend_careers(StudentID, AllRecommendations),
    take_first(N, AllRecommendations, Recommendations).

take_first(0, _, []) :- !.
take_first(_, [], []) :- !.
take_first(N, [Head | Tail], [Head | Rest]) :-
    N > 0,
    NextN is N - 1,
    take_first(NextN, Tail, Rest).

% Optional helper: show recommendations in a readable format.
show_recommendations(StudentID) :-
    recommend_careers(StudentID, Recommendations),
    (
        Recommendations = []
        ->
        format('No career recommendations found for student ~w.~n', [StudentID])
        ;
        forall(
            member(rec(Career, Score, Matches), Recommendations),
            format('Career: ~w | Match score: ~w | Matching interests: ~w~n',
                   [Career, Score, Matches])
        )
    ).

% =========================================================
% Weighted score used by the app:
% interests 50% + direct skills 35% + courses/projects 15%
% =========================================================
resource_skill(StudentID, Skill) :-
    completed_courses(StudentID, Course),
    course(Course, Skill).
resource_skill(StudentID, Skill) :-
    completed_projects(StudentID, Project),
    project(Project, Skill).

weighted_score(StudentID, Career, Score, Percent, Shared) :-
    career(Career),
    findall(S, required_skill(Career, S), Required),
    length(Required, Total),
    Total > 0,
    matched_interests(StudentID, Career, Shared),
    length(Shared, SharedCount),
    aggregate_all(count, career_interest(Career, _), InterestCount),
    aggregate_all(count,
        ( member(S, Required), once(student_skill(StudentID, S)) ),
        Direct),
    aggregate_all(count,
        ( member(S, Required), \+ student_skill(StudentID, S),
          once(resource_skill(StudentID, S)) ),
        Resources),
    aggregate_all(count,
        ( member(S, Required), once(has_skill(StudentID, S)) ),
        Covered),
    ( InterestCount =:= 0 -> InterestScore = 0
    ; InterestScore is SharedCount / InterestCount * 100 ),
    Raw is InterestScore * 0.50
         + Direct / Total * 100 * 0.35
         + Resources / Total * 100 * 0.15,
    Raw > 0,
    Score is round(Raw * 100) / 100,
    Percent is round(Covered / Total * 100).

ranked_careers(StudentID, Sorted) :-
    findall((Score-Count)-r(Career, Score, Percent, Shared),
        ( weighted_score(StudentID, Career, Score, Percent, Shared),
          length(Shared, Count) ),
        Pairs),
    sort(1, @>=, Pairs, Sorted).
