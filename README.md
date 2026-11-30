# Closing Auction & Overnight Reversal

An empirical study of late-day price movements, overnight reversals, and the role of closing auctions in U.S. equities.

**MMF 1941 — Financial Data Analysis & Strategies**  
Master of Mathematical Finance | University of Toronto

---

## Research Question

When a stock rises or falls during the final minutes of trading, does part of that movement reverse by the next morning?

And does the size of the closing auction make a difference?

Closing auctions bring together buy and sell orders to determine an official closing price. In principle, greater auction participation could help absorb temporary buying or selling pressure. But it is also possible that auction activity contributes to price movements rather than reducing them.

We investigate both questions using historical market data.

## Data & Methodology

Our main analysis covers **15 U.S. stocks, 37,160 stock-day observations, and the period 2016–2025**. We also examine SPY separately as an ETF benchmark.

We combine two data sources:

- **RiskLab:** One-minute stock prices used to measure price changes during the final ten minutes of continuous trading.
- **Bloomberg:** Official closing prices, next-session opening prices, closing-auction volumes, and daily trading volumes.

For each stock and trading day, we calculate the final-ten-minute return and the return from the official close to the next market opening.

We then use a panel regression to examine their relationship and test whether it changes with closing-auction participation, measured as the proportion of daily trading volume executed in the primary exchange's closing auction.

The analysis accounts for differences across stocks and calendar months. We also use clustered confidence intervals and a block bootstrap to assess uncertainty.

## Main Results

### 1. Late-day price movements tend to reverse overnight

We find a negative relationship between returns in the final ten minutes and subsequent overnight returns.

| Result | Estimate | 95% bootstrap confidence interval |
|---|---:|---|
| Overnight reversal (β) | **−0.471** | **[−0.826, −0.055]** |
| Auction participation interaction (δ) | +0.815 | [−1.065, 2.243] |

At average auction participation, a **1 percentage-point higher return during the final ten minutes is associated with approximately 47 basis points less overnight return**, holding the other model variables constant.

The confidence interval for this relationship is entirely below zero.

The result also remains negative when we:

- Use alternative 5-, 15-, and 30-minute windows.
- Account for dividend adjustments and exclude identified corporate-action dates.
- Exclude early-close sessions.
- Remove individual stocks from the sample one at a time.

Fourteen of the fifteen individual stock estimates are negative.

### 2. Does greater closing-auction participation reduce reversal?

This result is less clear.

For the same 1% final-ten-minute price movement, the estimated overnight response is:

| Auction participation | Estimated overnight response |
|---|---:|
| Lower participation | −50.1 bp |
| Higher participation | −45.1 bp |

The estimated difference is around **5 basis points**, suggesting slightly less reversal when auction participation is higher.

However, its 95% bootstrap confidence interval is **[−6.6, 13.9] basis points**, which includes zero.

We therefore **cannot conclude that greater closing-auction participation reduces overnight reversal**. The interaction result is also not consistent across the different closing-window lengths.

## What We Conclude

The main finding is that late-day price movements are associated with a meaningful overnight reversal in our sample.

This is consistent with the idea that some price movements near the close may reflect temporary trading pressure rather than lasting changes in value. However, the data do not establish what causes the reversal.

The role of the closing auction remains an open question. Although the estimated relationship points toward weaker reversal on higher-participation days, the evidence is not strong enough to support that conclusion.

## Limitations

There are several reasons to interpret the results carefully:

- The sample consists of 15 selected U.S. stocks, not the entire market.
- Bloomberg official closing prices are not independently verified as auction execution prices for every observation.
- The next-session opening price is not necessarily the opening-auction execution price.
- The auction-volume measurements and corporate-action records have some coverage and adjustment limitations.
- The analysis identifies statistical relationships, not causal effects.

We also do not test trading costs, execution feasibility, or profitability. The observed reversal should not be interpreted as a demonstrated trading strategy.

## Reproducibility

The empirical analysis is complete and has passed its final quality checks.

- **15 equities and 37,160 eligible stock-day observations** in the primary sample.
- **41 empirical model specifications**, including robustness and individual-stock analyses.
- Trading-date clustered inference and 499 block-bootstrap replications.
- Five automated tests passed.
- Regression estimates, bootstrap results, and figures reproduced successfully in an isolated replay.

A complete research bundle, including the analytical inputs needed to reproduce the results, has been delivered to the professor's shared course workspace.

### Public Repository

This GitHub repository contains the research code, tests, and methodological documentation.

The underlying RiskLab and Bloomberg data are licensed and are not redistributed publicly. Rebuilding the analytical panel requires access to those sources.

The private course delivery includes the saved analytical panel, source workbooks, results, and reproduction instructions.

## Project Status

**Empirical research completed — November 2026.**

The project has been validated and delivered to the shared course workspace. Project 2 has also been selected for the final research poster.

---

*Academic research project. Not investment advice.*
