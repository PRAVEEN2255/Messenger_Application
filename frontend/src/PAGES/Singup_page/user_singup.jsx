import './user_singup.css'

export default function Sing_up(){


    return (
        <div>
            <form className={"creating_account"}>
                <input className={"name"} placeholder={"Name"} />
                <input className={"Username"} placeholder={"user name"}/>
                <input className={"password-"} placeholder={"Password"}/>
                <input className={"mail"} placeholder={"Email"}/>
                <input className={"mobile"} placeholder={"Mobile Number"}/>
                <button type = 'submit' className={"submit"}>Submit</button>
            </form>
        </div>
    )
}