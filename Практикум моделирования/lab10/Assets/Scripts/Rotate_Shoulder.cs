using UnityEngine;

public class Rotate_Shoulder : MonoBehaviour
{
    public float rotateSpeed = 25f;
    public float left_lim = -80f;
    public float right_lim = 80f;

    void FixedUpdate()
    {
        Debug.Log("Вращение плеча: " + transform.localRotation.eulerAngles);

        if (Input.GetKey(KeyCode.Alpha3))
        {
            transform.Rotate(Vector3.left * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.x <= (360f + left_lim) && angles.x > right_lim + 1f)
            {
                _localRotation.eulerAngles = new Vector3(360f + left_lim, angles.y, angles.z);
                transform.localRotation = _localRotation;
            }
        }

        if (Input.GetKey(KeyCode.Alpha4))
        {
            transform.Rotate(Vector3.right * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.x >= right_lim && angles.x < (360f + left_lim) - 1f)
            {
                _localRotation.eulerAngles = new Vector3(right_lim, angles.y, angles.z);
                transform.localRotation = _localRotation;
            }
        }
    }
}