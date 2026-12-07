# Create Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `User` (`portfolio_component_user_group`)\
> **State:** `—` → `draft`\
> **Inline Actions:** `action_compute_progress` (Compute Progress)

## Pre-Condition

- **Data:** A **Portfolio** exists (see `portfolio`) and is not cancelled.
- **Data:** For the Compute Progress step, the **Progress Method** is **Python Code**
  and the progress code is filled in.
- **Access:** User is in group `User` (`portfolio_component_user_group`) or the higher
  `Validator` group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Title** _(required)_: Enter a short title that identifies the component. It is
     shown next to the document number in the document name.
   - **Portfolio** _(required)_: Select the portfolio that the component is proposed to.
   - **Date Start** _(required)_: Enter the first day of the component.
   - **Date End** _(required)_: Enter the last day of the component.
   - **Responsible**: automatically filled with the current user. Change if needed.
   - **Progress Method** _(required)_: automatically defaulted to **Milestones**. Choose
     **Manual** or **Python Code** instead if progress is not measured by milestones.
   - **Work Type** _(required)_: automatically defaulted to **Project**. It is on the
     **Classification** tab. Choose **Service**, **Process**, **Event**, **Program** or
     **Experiment** instead if the component is another kind of work.
4. Optionally fill in the other fields:
   - **Owner** and **Department**: Select the employee and the department that carry out
     the component.
   - On the **Classification** tab, the **Portfolio Mode** is filled from the **Work
     Type** (**Run** for **Service** and **Process**, **Improve** for the others) and
     can be changed. You may also type a **Decision Note**.
   - Add lines in the **Logic Model** tab. Repeat the following steps as many times as
     needed:
     - Click **Add a line**.
     - Fill in each line with:
       - **Stage** _(required)_: Select the stage of the logic model, from **Input** to
         **North Star Contribution**.
       - **Description** _(required)_: Describe what happens at this stage.
       - **Assumption**: Type the assumption that has to hold for this stage.
5. On the **Progress** tab, prepare how progress is measured:
   - **Milestones**: click **Add a line** for each milestone and fill in **Name**,
     **Weight (%)** and **Deadline**. The weights must add up to 100 before the
     component can be started (see `07-start`).
   - **Manual**: type the **Manual Progress (%)**.
   - **Python Code**: type the progress code, which assigns the figure to `result`, then
     click **Compute Progress** to store the figure as the progress. You may also leave
     the code for later — the progress stays 0 until the button is clicked, and every
     change to the code needs another click.
6. Click **Save**.

## Post-Condition

- The record is listed under its title, and the title is searchable. Once a number is
  assigned, the name shows **number - title**.
- A new Portfolio Component record is created in **Draft** status.
- The document number (**Name**) still shows **/** — it is only assigned when the
  component is started (see `07-start`).
- The component is listed on the **Components** tab of its portfolio.
- The **Proposal Date** shows today. When the portfolio has an **Intake Deadline** that
  is earlier than the **Proposal Date**, **Late Proposal** is ticked.
- The **Health** stays empty until the component is started.
