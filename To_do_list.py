tasks = []

while True:
    print("\n To Do List:")
    print("1. Add task:")
    print("2. View task:")
    print("3. Remove task:")
    print("4. Exit")

    choice = input("Choose No: ")

    if choice== '1':
        task = input("Enter task: ")
        tasks.append(task)
        print("Task Added!!!")

    elif choice=='2':
        print("\n Your Task !")
        for i, task in enumerate(tasks, start=1):
            print(f"{i}, {task}")

    elif choice=='3':
        task = input("Enter task to remove: ")
        if task in tasks:
            tasks.remove(task)
            print("Task Removed!!!")
        else:
            print("Task Not Found......")

    elif choice=='4':
        print("Bye bye.....")

    else:
        print("Invalid!!")
        
