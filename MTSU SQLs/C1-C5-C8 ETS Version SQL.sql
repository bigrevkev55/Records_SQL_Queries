
--Author:  Kevin Thomas, Associate Director of Enrollment Technical Services
--Date:    01-DEC-2026
--Purpose: This query seeks to find students with C1, C5, C8 holds but who do not need to have the hold
--         removed by ETS becuase they took either Study Abroad, National Student Exchange, FA Consortium, or Thesis Dissertation courses 
--Note:    To get the list of Banner ID's run the "C1-C5-C8 Holds to Check Slate & Banner ETS Version" Slate query, copy and paste them 
--         using Copilot or approved Ai agent.  Can also use this to verify no holds were accidentally ended by reviewing the "hold to" date.  

--         Compare SFRSTCR_TERM_Code to SPRHOLD_HLDD_CODE to make sure the FAC, SABR, etc course term is the same term as the C1,C5, or C8 hold. 

SELECT
    p.spriden_id,
    p.spriden_last_name,
    p.spriden_first_name,
    r.sfrstcr_term_code,
    r.sfrstcr_crn,
    s.ssbsect_subj_code,
    s.ssbsect_crse_numb,
    s.ssbsect_crse_title,
    s.ssbsect_gradable_ind,
    r.sfrstcr_rsts_code,
    h.sprhold_hldd_code,
    h.sprhold_reason,
    h.sprhold_from_date,
    h.sprhold_to_date
FROM
    spriden p
    JOIN sfrstcr r
        ON r.sfrstcr_pidm = p.spriden_pidm
    JOIN ssbsect s
        ON s.ssbsect_term_code = r.sfrstcr_term_code
       AND s.ssbsect_crn = r.sfrstcr_crn
    LEFT JOIN sprhold h
        ON h.sprhold_pidm = p.spriden_pidm
       AND h.sprhold_to_date > SYSDATE
       AND h.sprhold_release_ind = 'N'
WHERE
    p.spriden_change_ind IS NULL
    AND s.ssbsect_subj_code in ('FAC', 'SABR', 'NSE', 'FATD') --FAC = FA Consortium, NSE = National Student Exchange, SABR = Study Abroad, FATD = Thesis Dissertation 
    AND NVL(s.ssbsect_gradable_ind, 'N') <> 'Y'
    AND p.spriden_id IN (
           --This list came from C1-C5-C8 Holds ETS Version in Slate, give to approved Ai to get first 9 digits and wrap in ''

)

ORDER BY
    p.spriden_last_name,
    p.spriden_first_name,
    r.sfrstcr_term_code,
    r.sfrstcr_crn;