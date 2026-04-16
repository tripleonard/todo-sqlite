A Todo List Manager as a SQLite Database
=========================================

Are you a Python developer or have a terminal open all the time? Do you want a lightweight,
portable todo list manager with no server required? This (ridiculous waste of time?) may be for
you. A port of [todo-mysql](https://github.com/tripleonard/todo-mysql) to SQLite — inspired by
Gina Trapani's [todo.txt](https://github.com/ginatrapani/todo.txt-cli).

All your todos are stored in a single file at `~/.todo.db`. No MySQL server, no installation
beyond Python 3 (which ships with SQLite built in).

Installation
------------

	$ git clone https://github.com/tripleonard/todo-sqlite.git

	$ cd todo-sqlite

	$ chmod +x todo.py

Optionally, add it to your PATH for easy access from anywhere:

	$ ln -s $(pwd)/todo.py /usr/local/bin/todo

Usage
-----

Suggested operators are used for filtering (just a suggestion)

	@ - Context
	# - Project
	\ - People

To add a new todo, (priority level, 'task with @context')

	$ todo.py new 1 'buy milk @errand #home'

To list todos by priority

	$ todo.py list
	+----+----------+------------------------------------------------------+
	| id | priority | todo                                                 |
	+----+----------+------------------------------------------------------+
	| 12 |        1 | create inbox process for kiddos school forms @desk   |
	| 10 |        1 | create perl todo list manager @computer              |
	|  3 |        2 | order good to go card @computer                      |
	|  5 |        2 | buy \beth 1/2 violin @errand #home                   |
	| 11 |        2 | glue camera lens cap to strap @desk                  |
	|  4 |        3 | sched eye exam for scott @call #home                 |
	|  6 |        3 | call doc to schedule ingrown tow fix @call           |
	|  8 |        4 | organized DVD collection @desk                       |
	|  9 |        4 | scan notebook in to pdf @computer                    |
	|  7 |        4 | create wordpress.com acct for @computer              |
	+----+----------+------------------------------------------------------+

To list all todos with a specific context, project or person

	$ todo.py filter '@errand'
	+----+----------+-----------------------------+
	| id | priority | todo                        |
	+----+----------+-----------------------------+
	|  5 |        2 | buy beth 1/2 violin @errand |
	+----+----------+-----------------------------+

To mark complete, remove from list, and copy to done table for archiving

	$ todo.py do 14

To list the last 20 completed todos in descending completion order

	$ todo.py done

To change a priority level, first input is id of task and second is new priority

	$ todo.py pri 1 2

To append text to the end of a task (make sure there is a preceding space if desired)

	$ todo.py append 23 ' something at the end'

To prepend text to the beginning of a task (make sure there is a trailing space if desired)

	$ todo.py prepend 23 'something at the beginning '

To export the todo list to a plain text file (defaults to ~/todo.txt)

	$ todo.py export
	$ todo.py export ~/dropbox/todo.txt

To search _completed_ tasks by keyword

	$ todo.py find 'apple'

To display help

	$ todo.py help
