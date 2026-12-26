import './user_signin.css'

export default function Sing_in(){

  return (
    <div>
      <form className="login">
        <input
          className="email"
          type="email"
          placeholder="Email"
        />

        <input
          className="password"
          type="password"
          placeholder="Password"
        />

        <button className="signin" type="submit">
          Sign in
        </button>

        <button className="create" type="button">
          Create New Account
        </button>
      </form>
    </div>
  );
}


