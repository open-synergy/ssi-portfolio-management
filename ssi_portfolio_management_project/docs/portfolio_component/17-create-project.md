# Create Project — Portfolio Component

> **Module:** `ssi_portfolio_management_project`\
> **Extends:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `User` (`portfolio_component_user_group`)\
> **Requires:** `07-start`

## Pre-Condition

- **Module:** `ssi_portfolio_management_project` is installed.
- **Record:** Status is **On Progress**.
- **Record:** The component has no project yet. When it already has one, the **Create
  Project** button is not shown and the **Projects** smart button lists the existing
  projects.
- **Access:** User is in group `User` (`portfolio_component_user_group`) or the higher
  `Validator` group, which includes it.
- **Access:** User is also allowed to create projects, that is, in the **Project >
  Administrator** group (`project.group_project_manager`).

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the component to carry out through a project.
3. Click the **Create Project** button.
4. Open the **Settings** tab of the new project.

## Post-Condition

- The form of a new project opens. It is named after the component: the document number
  and the title of the component.
- The new project belongs to the company of the component.
- On the **Settings** tab of the project the **Portfolio Component** field shows the
  component.
- Back on the component, the **Projects** smart button (`action_view_project`) shows 1
  and opens the list of the projects of the component. The **Create Project** button is
  no longer shown.
- On a component that is not **On Progress** the button is not shown. Calling the action
  anyway is rejected with an error and no project is created.
- A project of another company cannot be linked to the component: saving it is rejected.
