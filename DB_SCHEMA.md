# Terminal OS Database Schema

## Table: User

| Fields      | Data Types | Constraints      | Relation | Remarks                 |
| :---------- | :--------- | :--------------- | :------- | :---------------------- |
| id          | UUID       | Primary Key      |          |                         |
| email       | Email      | Unique, Not Null |          | login                   |
| password    | String     | Not Null         |          | hashed                  |
| name        | String     | Not Null         |          |                         |
| type        | Enum       | Not Null         |          | admin/member            |
| role        | String     | Nullable         |          | dev/hr/ceo              |
| timezone    | Enum       | Nullable         |          | ist,etc                 |
| created\_at | DateTime   | Auto             |          |                         |
| updated\_at | DateTime   | Auto             |          |                         |
| status      | Enum       |                  |          | Deleted/inactive/active(default) |
| last\_seen  | DateTime   |                  |          |                         |

## Table: Team focus

| Fields  | Data Types | Constraints | Relation | Remarks |
| :------ | :--------- | :---------- | :------- | :------ |
| id      | UUID       | Primary Key |          |         |
| content | Text       | Not Null    |          |         |
| date    | Date       | Not Null    |          | daily   |

## Table: Task

| Fields        | Data Types | Constraints | Relation      | Remarks                |
| :------------ | :--------- | :---------- | :------------ | :--------------------- |
| id            | UUID       | Primary Key |               |                        |
| title         | String     | Not Null    |               |                        |
| description   | Text       | Nullable    |               |                        |
| status        | String     | Not Null    |               | todo/in\_progress/done |
| category      | String     | Nullable    |               | backend/marketing      |
| priority      | String     | Nullable    |               |                        |
| assignees     | JSON       | Nullable    |               |                        |
| created\_by   | UUID       | Not Null    | FK to User.id |                        |
| Blocker       | UUID       | Nullable    | FK to Task.id |                        |
| Blocker\_note | text       |             |               |                        |
| due\_date     | DateTime   | Nullable    |               |                        |
| created\_at   | DateTime   | Auto        |               |                        |
| updated\_at   | DateTime   | Auto        |               |                        |

## Table: message

| Fields         | Data Types | Constraints | Relation      | Remarks          |
| :------------- | :--------- | :---------- | :------------ | :--------------- |
| id             | UUID       | Primary Key |               |                  |
| chat\_room\_id | UUID       | Not Null    | FK Channel.id |                  |
| sender\_id     | UUID       | Not Null    | FK User.id    |                  |
| content        | Text       | Not Null    |               |                  |
| thread         | JSON       | Null        |               |                  |
| tag            | JSON       | Null        |               | array of user.id |
| created\_at    | DateTime   | Auto        |               |                  |
| updated\_at    | DateTime   | Auto        |               |                  |

## Table: Daily focus

| Fields   | Data Types | Constraints | Relation     | Remarks |
| :------- | :--------- | :---------- | :----------- | :------ |
| id       | UUID       | Primary Key |              |         |
| user\_id | UUID       | Not Null    | FK → User.id |         |
| content  | Text       | Not Null    |              |         |
| date     | Date       | Not Null    |              | daily   |

## Table: Workspace

| Fields        | Data Types | Constraints | Relation | Remarks             |
| :------------ | :--------- | :---------- | :------- | :------------------ |
| id            | UUID       | Primary Key |          |                     |
| company\_name | String     | Not Null    |          |                     |
| mission       | Text       | Nullable    |          |                     |
| stage         | String     | Nullable    |          |                     |
| team\_size    | Integer    | Nullable    |          |                     |
| stack         | Text       | Nullable    |          |                     |
| sprint\_goal  | Text       | Nullable    |          |                     |
| blockers      | Text       | Nullable    |          | high-level blockers |
| not\_doing    | Text       | Nullable    |          |                     |
| created\_at   | DateTime   | Auto        |          |                     |
| updated\_at   | DateTime   | Auto        |          |                     |

## Table: Decision

| Fields      | Data Types | Constraints | Relation      | Remarks         |
| :---------- | :--------- | :---------- | :------------ | :-------------- |
| id          | UUID       | Primary Key |               |                 |
| title       | String     | Not Null    |               |                 |
| content     | Text       | Not Null    |               | markdown        |
| created\_by | UUID       | Not Null    | FK to User.id | |
| created\_at | DateTime   | Auto        |               |                 |
| updated\_at | DateTime   | Auto        |               |                 |

## Table: Chat Room

| Fields      | Data Types | Constraints | Relation   | Remarks           |
| :---------- | :--------- | :---------- | :--------- | :---------------- |
| id          | UUID       | Primary Key |            |                   |
| name        | String     | Nullable    |            | null for DM       |
| type        | String     | Not Null    |            | channel/dm        |
| members     | JSON       |             |            | array of user ids |
| created\_by | UUID       | Nullable    | FK User.id | null for DM       |
| created\_at | DateTime   | Auto        |            |                   |

